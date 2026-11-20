# Google Flow Studio Brain Site

`site/` is the sanitized [Quartz](https://quartz.jzhao.xyz/) publish surface for the public subset of a vault.

Do not publish `.raw/`, source captures, internal ledgers, credentials, local paths, or private client data. Review `PUBLISHING_NOTICE.md` first.

Public exclusions come from the root distribution-policy.json. They include raw sources, Obsidian state, private projects, staging, history, source and claim ledgers, and verification reports. Both Quartz and the final sanitizer read that policy. File exclusions must not receive directory glob suffixes.

Quartz is a git repository, not an npm package, and needs Node 22 or later. The scripts use a POSIX shell. From the repository root:

```bash
npm --prefix site run setup                                          # clones Quartz v4.5.2 into site/.quartz
QUARTZ_CONTENT="$PWD/examples/sample-vault" npm --prefix site run build    # any vault root works
```

`build` copies `quartz.config.ts` into the Quartz checkout, renders the vault into `site/public/`, then runs `scripts/sanitize-public.mjs`, which removes excluded pages and rewrites private paths. Publish only `site/public/`.

The default is a local preview with no public hostname, sitemap, or RSS feed. Before any separately approved publication, set baseUrl to the actual hostname and enable those emitters. An empty baseUrl string breaks Quartz's 404 emitter, so the unset value is intentional. Review the entire rendered output before publication; filtering paths does not review the meaning of public prose.
