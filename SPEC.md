# File Downloader specification

| Implemented behavior | Acceptance |
|---|---|
| Accept a direct HTTP(S) URL and stream the response to disk with progress and transfer speed. | A mocked response written in chunks reproduces the original bytes; invalid schemes and embedded credentials are rejected before any request. |
| Choose a filename from explicit input, response headers or the URL. Save in the user's `Downloads` folder. | Check Unicode header names, URL decoding and custom names. Unsafe names cannot escape the folder or select reserved Windows device names. |
| Preserve existing files and publish only completed downloads. | A collision creates a numbered filename. An interrupted or incomplete download removes its partial file and leaves existing files intact. |

Requires Python 3.10+ and HTTP access to the file. The CLI does not resolve media-sharing pages or resume interrupted transfers.
