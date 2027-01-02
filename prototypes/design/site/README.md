# The private website
One Cloudflare Worker (`worker.js`) behind Cloudflare Access. Page and recordings both sit in the private R2 bucket `orchestrabuddy-media`:
`site/VERSION/…` is the page, `parsifal/SCENE/VERSION/mix-320/N.mp3` and `bar-times.json` the recordings. A changed recording or page gets a new VERSION folder; the Worker's `SITE` says which page is shown, so going back is changing one word.
Recordings, keys and addresses of people never go into this repository. `ALLOWED`, the list of who may come in, is a secret on Cloudflare.

1. `recordings.py PROJECT_FILES MEDIA` cuts the recordings at 320 kbps from the lossless mixes. `build.py PAGE DIST` makes the page that reads them.
2. `pack.py BUNDLES site/v2=DIST parsifal=MEDIA/parsifal` packs only what is new into bundles.
3. Ask Cloudflare for an upload session for the Worker `orchestrabuddy-loader` with BUNDLES/manifest.json, then `send.py BUNDLES SESSION.json ACCOUNT`.
4. Put up `loader.js` as `orchestrabuddy-loader` with the finishing token (assets), the bucket (MEDIA), `BUNDLES` (the bundle names) and a schedule of every minute. It unpacks three bundles a minute, leaving a mark `loaded/NAME` for each. Check the bucket, delete the loader. It can run once more minutes after it was deleted, so compare the page files again later; it never writes over a file that exists.
5. Set `SITE` to the new version.

Test on this machine with `wrangler dev` and an `access.dev` block (made-up address) in a copy of `wrangler.jsonc`.
