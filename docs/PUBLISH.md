# Publishing from a private workspace

Start with an independent destination. Keep the public checkout in a separate directory. Never push a development branch or its tags to the public remote. Deleting a file in a later commit leaves the earlier version in history.

## Review a file

Read each file you intend to share, including examples, test fixtures and workflow definitions. Check for personal details, internal URLs, secrets, copied conversations and references to excluded files. For a first run in a project without a manifest, the following example creates one entry for a reviewed README.

```sh
python -c "import hashlib,json,pathlib; p=pathlib.Path('README.md'); data=p.read_bytes().replace(b'\\r\\n',b'\\n'); f=open('.brain-publish.json','x'); json.dump([dict(source=p.name,sha256=hashlib.sha256(data).hexdigest())],f,indent=2); f.close()"
```

Add one object per file. The optional `target` field changes its relative path in the output. Use forward slashes and UTF-8 text. Hashes use LF line endings. To include a reviewed PNG screenshot, set `"format": "png"`, keep the original path and hash its raw bytes. Check the image and strip metadata before approving it. Commit the reviewed manifest in the development repository. Review any change to a digest alongside the file diff.

## Verify and export

```sh
brain publish --dry-run
brain publish --audit
brain publish --export ../public-copy
```

All three commands validate the same selection. The preview lists destination paths and digests. Audit prints the count. Export requires a new directory outside the project with an existing parent. It copies only verified bytes. The CLI rejects memory paths, symbolic links, duplicate targets, mismatched hashes and some common credential patterns. It cannot recognize every secret or judge whether prose belongs in public.

Build and test the snapshot in a temporary copy. Check the package contents and links. Compare the clean snapshot against a fresh clone of the public repository. Review removals and any contributions made there before copying changes. Run `git remote -v`, inspect `git diff --cached` in the public clone and submit the update from that clone only.

## Local memory

Use `brain init --name Demo --prefix DM --memory local` for a new private workspace. Check `git status --ignored`. Preserve the ignore rules across branch changes. Forced staging and previously tracked files can bypass ignore rules. Store exported HTML, JSON and backups outside the shared checkout. Switching the config manually does not untrack files or remove history.
