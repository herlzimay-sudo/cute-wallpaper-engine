#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch-drive ComfyUI through its HTTP API with a prompt list + varying seeds.

Workflow format
---------------
Export the workflow from ComfyUI in **API format** (the workflow menu item
"Export (API)" / "Save (API Format)"; enable dev mode options if you don't see it).
That file is a JSON dict: {"3": {"class_type": "KSampler", "inputs": {...}}, ...},
not the UI-format {"nodes": [...]} file. This script auto-detects the positive and
negative CLIPTextEncode nodes by following the sampler's positive/negative links
(including through conditioning nodes) and sets their `text` inputs. It also sets
sampler seed(s) and SaveImage `filename_prefix`.

Example
-------
    python comfy_batch.py --workflow wai_illustrious.api.json \
        --prompts-file prompts.txt --negative "lowres, bad anatomy, text, watermark" \
        --count 4 --seed-base 1000 --out raw --prefix hero

    # offline validation (no server calls):
    python comfy_batch.py --workflow wf.json --prompt "1girl" --count 2 --dry-run

Server assumptions
------------------
ComfyUI running at http://127.0.0.1:8188 (start it yourself, e.g.
`D:\\ComfyUI-AKI\\python\\python.exe main.py --listen 127.0.0.1 --port 8188`).
Only Python stdlib is used (urllib). No extra pip installs.
"""
import argparse
import copy
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid


# --------------------------------------------------------------------------- workflow helpers
def load_workflow(path):
    wf = json.load(open(path, "r", encoding="utf-8"))
    if not isinstance(wf, dict) or "nodes" in wf:
        raise SystemExit("This is UI-format JSON. Export the workflow in API format first "
                         "(ComfyUI menu: Export (API)); see the docstring.")
    for nid, node in wf.items():
        if not isinstance(node, dict) or "class_type" not in node:
            raise SystemExit(f"node {nid} is not an API-format node")
    return wf


def _is_link(v):
    return isinstance(v, list) and len(v) == 2 and isinstance(v[0], str)


def ancestors(wf, start, seen=None):
    """Node ids reachable upstream from start (including start)."""
    if seen is None:
        seen = set()
    if start in seen or start not in wf:
        return seen
    seen.add(start)
    for v in wf[start].get("inputs", {}).values():
        if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str) and v[0] in wf:
            ancestors(wf, v[0], seen)
    return seen


def find_text_nodes(wf, sampler_id, direction):
    """Find CLIPTextEncode nodes feeding sampler's positive/negative input."""
    node = wf[sampler_id]
    inputs = node.get("inputs", {})
    direct = inputs.get(direction)
    if not (isinstance(direct, list) and len(direct) == 2 and isinstance(direct[0], str)):
        return []
    root = direct[0]
    if root not in wf:
        return []
    if wf[root].get("class_type") == "CLIPTextEncode":
        return [root]
    # Follow conditioning passthroughs (e.g. ConditioningCombine/ControlNetApply) upstream.
    ids = ancestors(wf, root)
    return sorted([i for i in ids if wf[i].get("class_type") == "CLIPTextEncode"])


def find_samplers(wf):
    out = []
    for nid, node in wf.items():
        ct = node.get("class_type", "")
        if ct in ("KSampler", "KSamplerAdvanced"):
            out.append(nid)
        elif "positive" in node.get("inputs", {}) and "negative" in node.get("inputs", {}):
            out.append(nid)
    return out


def auto_text_nodes(wf):
    pos, neg, samplers = set(), set(), find_samplers(wf)
    for sid in samplers:
        pos.update(find_text_nodes(wf, sid, "positive"))
        neg.update(find_text_nodes(wf, sid, "negative"))
    return sorted(pos), sorted(neg), samplers


def set_prompt(wf, pos_ids, neg_ids, prompt, negative):
    for nid in pos_ids:
        wf[nid].setdefault("inputs", {})["text"] = prompt
    if negative is not None:
        for nid in neg_ids:
            wf[nid].setdefault("inputs", {})["text"] = negative


def set_seeds(wf, seed, batch_size=None):
    changed = []
    for nid, node in wf.items():
        ct = node.get("class_type", "")
        inp = node.setdefault("inputs", {})
        if ct in ("KSampler", "KSamplerAdvanced") or "positive" in inp:
            for key in ("seed", "noise_seed"):
                if key in inp and isinstance(inp[key], int):
                    inp[key] = int(seed)
                    changed.append((nid, key))
            if batch_size and "batch_size" in inp and isinstance(inp["batch_size"], int):
                inp["batch_size"] = int(batch_size)
    # Some custom sampler nodes take a seed but are not named KSampler; catch plain seed inputs.
    if not changed:
        for nid, node in wf.items():
            inp = node.get("inputs", {})
            for key in ("seed", "noise_seed"):
                if key in inp and isinstance(inp[key], int):
                    inp[key] = int(seed)
                    changed.append((nid, key))
    return changed


def set_prefix(wf, prefix):
    for nid, node in wf.items():
        inp = node.get("inputs", {})
        if node.get("class_type") == "SaveImage" and "filename_prefix" in inp:
            inp["filename_prefix"] = prefix


# --------------------------------------------------------------------------- HTTP
def http_json(url, data=None, timeout=60):
    headers = {"Content-Type": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def submit(server, wf, client_id):
    body = json.dumps({"prompt": wf, "client_id": client_id}).encode("utf-8")
    try:
        resp = http_json(server + "/prompt", body)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"ComfyUI rejected the workflow ({e.code}):\n{detail[:4000]}")
    if resp.get("node_errors"):
        print("[warn] node_errors:", json.dumps(resp["node_errors"], ensure_ascii=False)[:2000])
    if "prompt_id" not in resp:
        raise SystemExit(f"unexpected /prompt response: {resp}")
    return resp["prompt_id"]


def wait_history(server, prompt_id, timeout):
    t0 = time.time()
    last_note = 0
    while time.time() - t0 < timeout:
        hist = http_json(server + "/history/" + urllib.parse.quote(prompt_id), timeout=30)
        if prompt_id in hist:
            return hist[prompt_id]
        if time.time() - last_note > 15:
            print(f"  ...waiting prompt {prompt_id} ({int(time.time() - t0)}s)")
            last_note = time.time()
        time.sleep(1.5)
    raise SystemExit(f"timeout after {timeout}s waiting for {prompt_id}")


def download_outputs(server, hist, outdir, prefix, seed):
    os.makedirs(outdir, exist_ok=True)
    saved = []
    for _nid, node_out in (hist.get("outputs") or {}).items():
        for item in node_out.get("images", []) or []:
            fn = item.get("filename")
            sub = item.get("subfolder", "")
            typ = item.get("type", "output")
            if not fn:
                continue
            q = urllib.parse.urlencode({"filename": fn, "subfolder": sub, "type": typ})
            with urllib.request.urlopen(server + "/view?" + q, timeout=120) as r:
                data = r.read()
            base, ext = os.path.splitext(fn)
            name = f"{prefix}_s{seed}_{_nid}_{base}{ext}"
            path = os.path.join(outdir, name)
            with open(path, "wb") as f:
                f.write(data)
            saved.append(path)
            print("  saved", path)
    return saved


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Batch-run ComfyUI API workflows with prompts + seeds.")
    ap.add_argument("--server", default="http://127.0.0.1:8188")
    ap.add_argument("--workflow", required=True)
    ap.add_argument("--prompt", action="append", default=[], help="positive prompt (repeatable)")
    ap.add_argument("--prompts-file", help="UTF-8 text file, one positive prompt per line; # comments skipped")
    ap.add_argument("--negative", default=None, help="negative prompt (omit to keep workflow's text)")
    ap.add_argument("--count", type=int, default=1, help="images per prompt (varying seed)")
    ap.add_argument("--seed-base", type=int, default=1000)
    ap.add_argument("--seed-step", type=int, default=1)
    ap.add_argument("--out", default="raw")
    ap.add_argument("--prefix", default="cute")
    ap.add_argument("--batch-size", type=int, default=None, help="override sampler batch_size")
    ap.add_argument("--positive-node", action="append", help="override positive CLIPTextEncode node id")
    ap.add_argument("--negative-node", action="append", help="override negative CLIPTextEncode node id")
    ap.add_argument("--timeout", type=int, default=900, help="seconds per image")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--save-workflow", action="store_true", help="dry-run: write each modified API workflow too")
    args = ap.parse_args()

    wf0 = load_workflow(args.workflow)
    prompts = list(args.prompt)
    if args.prompts_file:
        for line in open(args.prompts_file, "r", encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#"):
                prompts.append(line)
    if not prompts:
        raise SystemExit("no prompts given (use --prompt or --prompts-file)")

    auto_pos, auto_neg, samplers = auto_text_nodes(wf0)
    pos_ids = args.positive_node or auto_pos
    neg_ids = args.negative_node or auto_neg
    if not pos_ids:
        raise SystemExit("could not find a positive CLIPTextEncode node; use --positive-node")
    if not samplers:
        raise SystemExit("could not find a sampler node (KSampler/KSamplerAdvanced)")
    print("samplers:", samplers, "| positive:", pos_ids, "| negative:", neg_ids)
    if len(pos_ids) > 1:
        print("[warn] multiple positive text nodes found; all will receive the same prompt")

    jobs = []
    seed = args.seed_base
    for prompt in prompts:
        for _ in range(args.count):
            jobs.append((prompt, seed))
            seed += args.seed_step

    client_id = str(uuid.uuid4())
    print(f"jobs: {len(jobs)} | server: {args.server} | out: {args.out}")

    for idx, (prompt, sd) in enumerate(jobs, 1):
        wf = copy.deepcopy(wf0)
        set_prompt(wf, pos_ids, neg_ids, prompt, args.negative)
        seed_changed = set_seeds(wf, sd, args.batch_size)
        set_prefix(wf, f"{args.prefix}_s{sd}")
        if args.dry_run:
            print(f"[{idx}/{len(jobs)}] seed={sd} seeds_changed={seed_changed}")
            print("   prompt:", prompt[:120])
            if args.save_workflow:
                os.makedirs(args.out, exist_ok=True)
                p = os.path.join(args.out, f"dryrun_{idx:03d}_s{sd}.json")
                json.dump(wf, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
                print("   wrote", p)
            continue
        print(f"[{idx}/{len(jobs)}] seed={sd} prompt={prompt[:80]!r}")
        pid = submit(args.server, wf, client_id)
        hist = wait_history(args.server, pid, args.timeout)
        files = download_outputs(args.server, hist, args.out, args.prefix, sd)
        if not files:
            print("  [warn] no images in history outputs; check ComfyUI logs / workflow outputs")
    print("done")


if __name__ == "__main__":
    main()
