# Build Data Tools

`tools/build_data.py` follows the Better4KHDTexture build-data tool, which was adapted from `dzxrly/MHST3-NormalOtomonScale`. It stores large build-only JSON files as GitHub Release assets. The copied tool is covered by the [MIT license](LICENSE).

The default build-data files are listed below.

```text
data/rszMHWS.json
data/il2cpp_dump.json
```

The `build-data` release contains these assets.

```text
rszMHWS.json.gz
rszMHWS.json.gz.sha256
il2cpp_dump.json.gz
il2cpp_dump.json.gz.sha256
```

## Upload

Install and log in to GitHub CLI.

```powershell
gh auth login
```

Then run this from the repository root.

```powershell
python tools/build_data.py upload
```

To see the compressed asset sizes and checksums without uploading, run a dry run.

```powershell
python tools/build_data.py upload --dry-run
```

To process only one file, use `--file`.

```powershell
python tools/build_data.py upload --file data/rszMHWS.json
```

Before a release, maintainers should upload any changed template archive and its `.sha256` checksum file (using `--file` to sync only the changed file when appropriate). Uploading also refreshes the `build-data` Release title and body.

## Download

Local builds use PyREUser3 0.10.3 or later with the unpacked Steam 1.43.0.0 RSZ template (`data/rszMHWS.json`, 107,461,354 bytes) and the matching IL2CPP dump (`data/il2cpp_dump.json`). After a fresh clone, run the command below to download both synced files from `build-data`.

GitHub Actions runs the same command before building. Without `--file`, it replaces both local files.

```powershell
python tools/build_data.py download
```

To download only a missing file, pass `--file`. For example, if only the dump is missing, run `python tools/build_data.py download --file data/il2cpp_dump.json`.

The tool downloads each `.gz` and its matching `.sha256`, verifies the compressed assets, and unpacks the selected files before restoring them to `data/`.

## Notes

- Run `python tools/build_data.py list` to see configured assets and the current local inputs.
- Git ignores `data/rszMHWS.json` and `data/il2cpp_dump.json`. Keep `data/Enums_Internal.json` in Git.
- Re-run `python tools/build_data.py upload` when the matched metadata files change.
- The tool looks for the repository in `GITHUB_REPOSITORY`, `git remote.origin.url`, or `gh repo view`. Use `--repo owner/name` in a folder without a configured remote.
- Use `--tag` to select an alternate release. Download files are kept in `.temp/build_data/` by default. Use `--work-dir` to select a different download directory.
- The Steam patch sources for the small `.user.3` build inputs are listed in the [platform resource notes](../docs/platform-resources.md).
