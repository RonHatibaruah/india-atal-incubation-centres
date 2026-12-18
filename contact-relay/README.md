# Contact relay (Cloudflare Pages Function)

Receives the contact forms on the Flugelsoft Labs pages (the AIC Directory, and Crypto Grants Worldwide, which sends `form: "crypto-grants"`) and emails each message to `advisory@flugelsoft.com` through [Resend](https://resend.com). The Resend API key stays in Cloudflare as a secret and never appears in the website code.

## Deploy (one time)

```bash
cd contact-relay
npx wrangler login
npx wrangler pages project create flugelsoft-contact --production-branch main
npx wrangler pages deploy
npx wrangler pages secret put RESEND_API_KEY --project-name flugelsoft-contact
npx wrangler pages deploy
```

You type the Resend key when the `secret put` command asks for it. The relay's URL is then `https://flugelsoft-contact.pages.dev/api/contact`. Set it as `ENDPOINT` in `../flugelsoft-labs/index.html`.

## Settings (`wrangler.toml`)

- `TO_EMAIL`: where enquiries go.
- `FROM_EMAIL`: currently Resend's test sender, `onboarding@resend.dev`. Resend only delivers from it to the email address on your Resend account. Once you verify flugelsoft.com in Resend (Domains, then add the DNS records), change this to something like `Flugelsoft Labs <contact@flugelsoft.com>` and deploy again.
- `ALLOWED_ORIGINS`: the only sites allowed to post to the relay.

## Spam protection

- A hidden honeypot field that bots tend to fill in.
- A rule that the form must be open for at least 3 seconds before sending.
- Strict validation of every field.
- Each email's reply-to is set to the visitor, so you can reply directly.

For heavier spam protection, add Cloudflare Turnstile later.
