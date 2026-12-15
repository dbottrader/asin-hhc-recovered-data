# Publish note (2026-12-14)

The full 829-chat package ships as `gemini-chats-publish-2026-12-14.tar.gz`,
split into 5 base64 parts (GitHub connector is UTF-8 only).
Reassemble:

    cat gemini-chats-publish-2026-12-14.tar.gz.b64.part* | base64 -d > gemini-chats-publish-2026-12-14.tar.gz
    sha256sum gemini-chats-publish-2026-12-14.tar.gz   # expect cf9c89a61d8c201db8807b8fa53d00d28d6f8f0d949a42692c5b44d438460e28
    tar xzf gemini-chats-publish-2026-12-14.tar.gz

Tarball sha256: `cf9c89a61d8c201db8807b8fa53d00d28d6f8f0d949a42692c5b44d438460e28` (6652331 bytes). README.md / INDEX.md / INDEX.json /
SHA256SUMS / LICENSE alongside are copies of the files inside the tarball.
License MIT. Redaction grading in README.md.
