# Industrial Automation Field Notes

## Run locally

Unzip the download and open a terminal in the extracted folder. With Python 3 installed, run `py preview.py` on Windows or `python3 preview.py` on macOS or Linux. Open http://127.0.0.1:8765. Press Ctrl+C to stop the server.

## Publish on Cloudflare Workers

Run `python build.py` to create `dist`. For a manual deployment, upload the entire `dist` folder to the existing Worker.
For Git publishing, connect the existing Worker to this repository in Workers Builds. Use the repository root and `main` as the production branch. Set the build command to `python build.py` and the deploy command to `npx --yes wrangler@4.170.0 deploy`. Check the Worker's current routes before enabling builds and verify both the apex and www hosts after the first build.

## Update the site

To publish the next numbered article, copy a numbered file in `articles/` and give it the next number and a stable slug, for example `05-alarm-evidence.html`. Update the heading, meta description and article body in that HTML file. The build adds the page, Articles dropdown entry, archive card, category link and sitemap entry from that file. An optional `<meta name="published" content="YYYY-MM-DD">` records the verified publication date. Keep examples cleared for public use.

Run `python build.py` before using `python preview.py`. Commit and push the article to the production branch after review. The configured Worker will build the site from source. Shared CSS, images and JavaScript are in `assets/`.
