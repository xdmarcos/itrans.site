# itrans.site

The website of iTrans-Coruña, the live bus times app for A Coruña: a landing page with the App Store download and its QR code, the privacy policy and the support page, in English, Spanish and Galician. It's a static site served by Cloudflare (Workers & Pages).

| Page | English | Spanish | Galician |
|---|---|---|---|
| Landing | `/` | `/es/` | `/gl/` |
| Privacy policy | `/privacy/` | `/es/privacy/` | `/gl/privacy/` |
| Support | `/support/` | `/es/support/` | `/gl/support/` |
| App Store (short link in the QR code) | `/get` | | |

## How it's made

- `content/` holds the words. `<language>.json` has the landing page and the parts every page shares. `<language>/privacy.html` and `<language>/support.html` have those pages' text.
- `build.py` turns them into the pages in `public/`. It needs Python 3 and no packages. The App Store id, the support email and the site's address are at its top.
- `public/` is the site exactly as it's served, committed so Cloudflare needs no build step. `public/assets/site.css` is the stylesheet, and `public/_headers` and `public/_redirects` are read by Cloudflare.
- `scripts/make-assets.sh` makes the images in `public/assets/` from the app repo: the icons, the screenshots as WebP, the QR code and the link previews.

## Changing something

1. Edit `content/` (or `public/assets/site.css`).
2. Run `python3 build.py`.
3. Look at it locally: `python3 -m http.server 8765 -d public`, then open http://127.0.0.1:8765/. The short links and the 404 page only work on Cloudflare.
4. Commit `content/` and `public/` together. `python3 build.py --check` fails if `public/` wasn't rebuilt.

When a policy changes, update its "Last updated" date in all three languages.

New screenshots or a new icon: run the app repo's `scripts/app-store-screenshots.sh`, then `scripts/make-assets.sh ../iTransCO-27` here. That needs `cwebp` (`brew install webp`).

The fonts are Atkinson Hyperlegible Next (SIL Open Font License, `public/assets/fonts/OFL.txt`), cut down to Latin with `pyftsubset` from fontTools. The App Store badges are Apple's, from Apple's marketing tools. Apple has no Galician badge, so the Galician page uses the English one, as Apple's guidelines ask.

## Putting it online with Cloudflare

You do this once, in the Cloudflare dashboard.

1. **Domain.** Add `itrans.site` to Cloudflare, or buy it there, and let its nameservers move to Cloudflare.
2. **Site.** Go to Workers & Pages › Create › Import a repository, and pick `xdmarcos/itrans.site`. Leave the build command empty. The deploy command is `npx wrangler deploy`, which reads `wrangler.jsonc` and publishes `public/`. Every push to `main` publishes again, and other branches get a preview address.
   - If you'd rather use Pages: Create › Pages › Connect to Git, framework preset None, build command empty, build output directory `public`. `_headers`, `_redirects` and `404.html` work there too.
3. **Custom domain.** In the project's Settings › Domains & Routes, add `itrans.site`, and `www.itrans.site` if you like. Then add a redirect rule from `www` to the bare domain.
4. **HTTPS.** In SSL/TLS, choose Full (strict) and turn on Always Use HTTPS. Turn on HSTS once the site works.
5. **Email.** Email › Email Routing: add the address `support@itrans.site` and forward it to your own inbox. Cloudflare adds the DNS records. People who write in see only `support@itrans.site`. To reply from that address, add it as a "Send mail as" address in your mail app, or use a sending service.
6. **Visit counts (optional).** Turn on Web Analytics for the site. It uses no cookies, and `_headers` already allows its script. The privacy policy says it's used: if you leave it off, remove that sentence from the three `privacy.html` files.

## App Store Connect

| Field | English | Spanish | Galician |
|---|---|---|---|
| Support URL | `https://itrans.site/support/` | `https://itrans.site/es/support/` | `https://itrans.site/gl/support/` |
| Marketing URL | `https://itrans.site/` | `https://itrans.site/es/` | `https://itrans.site/gl/` |
| Privacy policy URL | `https://itrans.site/privacy/` | `https://itrans.site/es/privacy/` | `https://itrans.site/gl/privacy/` |

Put the site online before entering these: App Review opens them.

## Checks before going live

- `https://itrans.site/get` opens the app's App Store page, and so does the QR code (scan it with an iPhone).
- Safari on iPhone shows the App Store banner at the top of the page.
- `support@itrans.site` reaches your inbox.
- Sharing the address in Messages shows the preview image.
- The security headers are in place: check https://securityheaders.com/?q=itrans.site.
