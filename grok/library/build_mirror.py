#!/usr/bin/env python3
"""Build the Grok conversation mirror from the xAI "Export Account Data" archive.

Reads: extracted/ttl/30d/export_data/*/prod-grok-backend.json
Writes: chats/NNN-slug.md, INVENTORY.txt, artifacts/ + artifacts/ARTIFACT-INDEX.md
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
EXP_JSON = glob.glob(os.path.join(
    HERE, "extracted/ttl/30d/export_data/*/prod-grok-backend.json"))[0]
ASSET_DIR = os.path.join(os.path.dirname(EXP_JSON), "prod-mc-asset-server")
CHATS_DIR = os.path.join(HERE, "chats")
ART_DIR = os.path.join(HERE, "artifacts")


def ts_ms(resp):
    ct = resp.get("create_time")
    if isinstance(ct, dict):
        n = (ct.get("$date") or {}).get("$numberLong")
        if n:
            try:
                return int(n)
            except (TypeError, ValueError):
                pass
    return 0


def iso(ms):
    if not ms:
        return ""
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slugify(title, n):
    s = (title or f"untitled-{n}").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60].strip("-")
    return s or f"conversation-{n}"


def sender_label(s):
    s = (s or "").lower()
    if s == "human":
        return "USER"
    return "GROK"


def detect_ext(path):
    """Extension from magic bytes via `file`; fallback to content sniffing."""
    try:
        out = subprocess.run(["file", "-b", "--extension", path],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        ext = out.split("/")[0].strip()
        if ext and ext != "???":
            return ext
    except Exception:
        pass
    try:
        with open(path, "rb") as f:
            head = f.read(16)
    except OSError:
        return "bin"
    if head.startswith(b"\x89PNG"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"%PDF"):
        return "pdf"
    if head.startswith(b"PK\x03\x04"):
        return "zip"
    if head.startswith(b"GIF8"):
        return "gif"
    if head.startswith(b"RIFF") and len(head) >= 12 and head[8:12] == b"WEBP":
        return "webp"
    try:
        head.decode("utf-8")
        return "txt"
    except UnicodeDecodeError:
        return "bin"


def main():
    with open(EXP_JSON, encoding="utf-8") as f:
        data = json.load(f)

    convs = data.get("conversations", [])
    convs.sort(key=lambda c: c.get("conversation", {}).get("create_time", ""))

    os.makedirs(CHATS_DIR, exist_ok=True)
    os.makedirs(ART_DIR, exist_ok=True)

    # uuid -> conversation title (from file_attachments and asset_ids)
    uuid_to_title = {}
    total_blocks = 0
    dates = []
    rows = []

    for n, item in enumerate(convs):
        conv = item.get("conversation", {})
        cid = conv.get("id", "")
        title = (conv.get("title") or "Untitled").strip()
        created = conv.get("create_time", "")
        if created:
            dates.append(created[:10])
        responses = item.get("responses", [])
        for it in responses:
            for a in ((it.get("response") or {}).get("file_attachments") or []):
                uuid_to_title.setdefault(a, title)
        for a in (conv.get("asset_ids") or []):
            uuid_to_title.setdefault(a, title)

        share = ""
        for it in responses:
            sl = it.get("share_link")
            if isinstance(sl, dict) and sl.get("share_link_id"):
                share = sl["share_link_id"]
                break
            elif isinstance(sl, str) and sl:
                share = sl
                break

        ordered = sorted(responses, key=lambda it: ts_ms(it.get("response", {})))
        total_blocks += len(ordered)

        lines = [f"# {title}", f"conversation_id: {cid}",
                 f"created_at: {created}"]
        if share:
            lines.append(f"share_link_id: {share}")
        summary = (conv.get("summary") or "").strip()
        if summary:
            lines.append(f"summary: {summary[:500]}")
        lines.append("")

        for it in ordered:
            r = it.get("response", {})
            label = sender_label(r.get("sender"))
            ms = ts_ms(r)
            lines.append(f"## {label} — {iso(ms)}")
            lines.append("")
            msg = r.get("message") or ""
            lines.append(msg.strip())
            think = r.get("thinking_trace") or ""
            agent_thinks = r.get("agent_thinking_traces") or []
            extra_thinks = []
            for at in agent_thinks:
                t = at.get("thinking_trace") if isinstance(at, dict) else None
                if t:
                    extra_thinks.append(str(t))
            combined = "\n\n".join([t for t in [think] + extra_thinks if t]).strip()
            if combined:
                lines.append("")
                lines.append("### Thinking trace")
                lines.append("")
                lines.append(combined)
            lines.append("")

        slug = slugify(title, n)
        fn = f"{n:03d}-{slug}.md"
        with open(os.path.join(CHATS_DIR, fn), "w", encoding="utf-8") as f:
            f.write("\n".join(lines).rstrip() + "\n")
        rows.append((fn, title, created[:10] if created else ""))

    # ---- artifacts ----
    art_rows = []
    if os.path.isdir(ASSET_DIR):
        for uuid in sorted(os.listdir(ASSET_DIR)):
            src = os.path.join(ASSET_DIR, uuid, "content")
            if not os.path.isfile(src):
                continue
            ext = detect_ext(src)
            dest_name = f"{uuid}.{ext}"
            shutil.copy2(src, os.path.join(ART_DIR, dest_name))
            size = os.path.getsize(src)
            art_rows.append((dest_name, uuid_to_title.get(uuid, "unattributed"), ext, size))

    with open(os.path.join(ART_DIR, "ARTIFACT-INDEX.md"), "w", encoding="utf-8") as f:
        f.write("# Grok export — artifact index\n\n")
        f.write(f"Source: xAI Export Account Data (2026-10-14). {len(art_rows)} files.\n\n")
        f.write("| File | Source conversation | Type | Size (bytes) |\n")
        f.write("|---|---|---|---|\n")
        for name, title, ext, size in art_rows:
            f.write(f"| {name} | {title} | {ext} | {size} |\n")

    # ---- inventory ----
    media_posts = data.get("media_posts", [])
    projects = data.get("projects", [])
    tasks = data.get("tasks", [])
    with open(os.path.join(HERE, "INVENTORY.txt"), "w", encoding="utf-8") as f:
        f.write("Grok conversation mirror (xAI Export Account Data), "
                f"built {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\n")
        f.write(f"source: {os.path.basename(EXP_JSON)} (xAI export 2026-10-14)\n")
        f.write(f"conversations: {len(convs)}\n")
        f.write(f"message blocks (user + grok responses): {total_blocks}\n")
        if dates:
            f.write(f"date range: {min(dates)} .. {max(dates)}\n")
        f.write(f"media_posts (imagine): {len(media_posts)}\n")
        f.write(f"projects: {len(projects)}\n")
        f.write(f"tasks: {len(tasks)}\n")
        f.write(f"asset files copied to artifacts/: {len(art_rows)}\n")
        f.write("\nConversation titles:\n")
        for i, (fn, title, dt) in enumerate(rows, 1):
            f.write(f"  {i:03d} {title} | {dt} | {fn}\n")

    print(f"conversations: {len(convs)}, message blocks: {total_blocks}, "
          f"artifacts: {len(art_rows)}, media_posts: {len(media_posts)}")


if __name__ == "__main__":
    main()
