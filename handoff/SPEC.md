# theconcretecfo.com — build spec

**Owner:** Pour Profit CFO Group (brand: The Concrete CFO)
**Handoff date:** December 3, 2026
**Status:** Prototypes approved by the owner. Your job is to make them a real, public website. Keep the approved wording and math exactly as they are unless the owner says otherwise.

---

## 1. What this site is for

Small concrete contractors (mostly owner-operators running one crew, Ohio) find out what their business costs them per working day: the **Get Out of Bed Cost**. The free check is a lead magnet. Its only goal is to get the contractor to **book a free 20-minute call**, where the owner offers her paid service, **Groundwork**.

Traffic will come from Facebook ads, short videos, Facebook groups and a QR code on printed cards at trade shows. Most visitors will be on a phone.

## 2. Pages and routes

| Route | File in this package | Notes |
|---|---|---|
| `/` | `site/index.html` | Landing page. Plain static HTML, inline styles, Google Fonts only. |
| `/check` | `site/check.html` | The Get Out of Bed Cost tool. Self-contained HTML + vanilla JS. |
| `/privacy` | *to create* | Plain privacy policy page. Draft it, mark it **DRAFT — owner and legal review required**, and do not publish ads until the owner approves it. |
| `/profit-check` | `reference/concrete-profit-check-prototype.html` | **Phase 2, not now.** A longer pricing tool. Don't deploy it yet. |

- Primary domain: **theconcretecfo.com** (HTTPS, `www` redirects to apex or the reverse, pick one).
- The owner also owns **concretecfo.com**: 301-redirect it (and its `www`) to `https://theconcretecfo.com`, keeping the path and query string.
- Add a favicon (simple text mark is fine) and Open Graph tags (title, description, a 1200×630 share image using the hero headline) so Facebook link previews look right.

## 3. Hosting (recommendation)

Static hosting with one serverless function is enough: Netlify, Vercel or Cloudflare Pages all work. Keep monthly cost near zero. Confirm the choice with the owner before buying anything. The owner uses **Google Workspace Business Standard** (her email is on pourprofitcfo.com).

## 4. Lead capture (the main new work)

The tool's last question, before results, asks for:

| Field | Required | Notes |
|---|---|---|
| First name | yes | |
| Email | yes | Basic format check already in the prototype (`okEmail`). |
| Phone | no | |
| Business name | no | |

The consent line under the form is approved copy: *"We'll email your results and occasional tips for concrete contractors. Unsubscribe anytime. We never sell your information."*

**On "See my number":**
1. Show the results immediately. **Never block or delay results on the network.** If the save fails, log it and move on.
2. `POST /api/lead` (serverless) with: the 4 fields, every answer in the `s` state object, the computed results from `calc(s)` (Get Out of Bed Cost, yearly bills, working days, crews, crew-days, pay per day, winter set-aside), a timestamp, and any `utm_*` query parameters from the landing URL (carry them from `/` to `/check`).
3. The function:
   - **Saves the lead** to a Google Sheet in the owner's Workspace (one row per lead). Confirm with the owner; a simple alternative is any form/CRM service she prefers.
   - **Emails the owner** a short notification (name, business, phone, their number) so she can follow up fast.
   - **Emails the contractor** their results: their Get Out of Bed Cost, the job table (half day, 1, 3, 5 days, with pay column if given), the winter set-aside, and a **Book my free call** button to the booking link. Use a transactional email service (Resend, Postmark, SendGrid or similar) sending from an address on a domain the owner controls, with SPF/DKIM set up.
4. Marketing emails later must include an unsubscribe link and the business's mailing address (CAN-SPAM). **The owner must supply the mailing address** — leave a clear placeholder until she does.
5. Basic spam protection: a honeypot field and simple rate limiting on `/api/lead`. No CAPTCHA unless spam becomes a problem.

## 5. Booking link

`https://calendar.app.google/cr1Dg2MzEfuiEjfXA` (Google Calendar appointment page, already set up by the owner). It's the `BOOK_URL` constant at the top of the tool's script and is hard-coded in the landing page's buttons. Open it in a new tab from the tool so the contractor doesn't lose their results.

## 6. Analytics

- Privacy-friendly page analytics (Plausible, or GA4 if the owner prefers).
- **Meta Pixel** on both pages, because the owner will run Facebook ads. Fire a `Lead` event when the lead form is submitted, and a custom event when the booking button is clicked. Add whatever cookie notice the owner's privacy policy calls for.
- Events to track: `check_started`, `check_step_<n>`, `lead_submitted`, `results_viewed`, `book_call_clicked` (with which page and button), `example_viewed`.

## 7. The math (don't change it)

All in `calc(s)` in `site/check.html`, a pure function.

```
monthly overhead  = sum of every checked bill (yearly amounts ÷ 12)
yearly overhead   = monthly overhead × 12
season days       = round(pour months × 4.33 × days per week)
working days      = season days − rain/weather days − holidays − office-only days
crew-days         = working days × crews
Get Out of Bed Cost (per crew-day) = round(yearly overhead ÷ crew-days)
pay per crew-day  = round(yearly take-home ÷ crew-days)          (0 if skipped)
winter bills      = monthly overhead × (12 − pour months)
winter pay        = yearly take-home ÷ 12 × (12 − pour months)
monthly set-aside during the season = (winter bills + winter pay) ÷ pour months
job overhead      = Get Out of Bed Cost × job days (rounded to the nearest half day)
```

Owner's pay is always kept separate from overhead, by design.

**Test cases** (use the tool's "See an example" button for #1):

| # | Inputs | Expected |
|---|---|---|
| 1 | Bills $1,940/mo; 9 months; 5 days/wk; lost days 25 + 5 + 10; 1 crew; take-home $60,000/yr | 195 season days → 155 working days; Get Out of Bed Cost **$150**; pay **$387**/day; every crew-day **$537**; 3-day job $450 / $1,161 / $1,611; winter bills $5,820, winter pay $15,000; set-aside **$2,313**/mo; $6,667/mo pay while pouring |
| 2 | Same as #1 but 2 crews | 310 crew-days; Get Out of Bed Cost **$75** |
| 3 | Same as #1 but 12 months | No winter section shown |
| 4 | Pay question skipped | Job table shows only the Get Out of Bed Cost column; winter text mentions bills only |

## 8. Placeholders and assumptions to confirm with the owner

- **Lost-day starting guesses** in the tool (`A.defaults`: rain 20, holidays 7, office 10). The owner may adjust for Ohio.
- **Landing page "About" section:** `[YOUR PHOTO]`, `[YOUR NAME]`, `[X YEARS]`, and a one-to-two sentence bio. Don't invent these.
- **Business mailing address** for emails.
- **Privacy policy** wording.
- No testimonials, client counts or results claims anywhere until the owner supplies real, permitted ones.

## 9. Quality bar

- Works and looks right at 360px wide; touch targets at least 44px; inputs 16px+ so phones don't zoom.
- Keyboard and screen-reader friendly (the prototype already uses real buttons, labels and checkboxes; keep it that way).
- Text contrast at least 4.5:1.
- Lighthouse 90+ for performance and accessibility on mobile.
- The tool already saves progress in `localStorage` (key `gob`); keep that.

## 10. Acceptance checklist

- [ ] `theconcretecfo.com` and `/check` load over HTTPS; `concretecfo.com` redirects
- [ ] Every "Find my number" button opens `/check`; every "Book" button opens the booking link
- [ ] Test cases 1–4 match exactly
- [ ] A test lead lands in the owner's sheet, the owner gets the notification email, and the contractor gets the results email with a working booking button
- [ ] Results still show when `/api/lead` is down
- [ ] UTM parameters from an ad link are saved with the lead
- [ ] Meta Pixel `Lead` event fires once per submission
- [ ] Privacy page exists and is marked DRAFT until approved
- [ ] Phone check at 360px: no sideways scrolling, nothing cut off

## 11. Out of scope for now

Payments, client logins, the Concrete Profit Check (`/profit-check`), a blog, and any change to the approved wording.
