# Playbook sources

This file lists every video and the checklist that the playbook is built from, with the status of each. [Other public sources](#other-public-sources) are listed after that table. Anyone can rerun the commands below and compare the result with the table.

## How this list was made

On 2026-12-16 both channels were listed with these commands, which print one video id and title per line:

```
yt-dlp --flat-playlist --print "%(id)s %(title)s" "https://www.youtube.com/@arsh-sanwarwala/videos"
yt-dlp --flat-playlist --print "%(id)s %(title)s" "https://www.youtube.com/c/ErrolTiozon/videos"
```

The first command lists 67 ThrillX videos and the second 109 Errol Tiozon videos. An earlier listing of 2026-12-09 had the same 67 ThrillX videos and 108 Errol Tiozon videos; the only change is one new Errol Tiozon video, `RKJVSJLZ73o`. Published dates are approximate because YouTube shows "N months ago" rather than a date.

Transcripts are fetched one video at a time into a private `.study/transcripts/` folder that is never committed:

```
yt-dlp --skip-download --write-auto-subs --sub-langs "en-orig,fil-orig,tl-orig" --sub-format vtt --sleep-requests 5 --sleep-subtitles 5 -o ".study/transcripts/%(id)s.%(ext)s" "https://youtu.be/<id>"
```

This asks only for the speech-recognition track in the spoken language (English, Filipino or Tagalog). YouTube refuses its translated tracks with HTTP 429, and its dubbed-audio tracks are in other languages. After an HTTP 429 the fetch waits 30 minutes, and it stops after three waits in a row.

## What the Status column means

- `queued`: the video is to be studied.
- `studied`: a note exists at `sources/<channel>/<id>.md`, or for the checklist at `sources/errol-checklist/`.
- `skipped`: the Note gives the reason. It is one of `member story`, `freelancing talk`, `page craft, not in the 0.5.0 study set (next refresh)` or `another topic outside page craft`, or it is `no transcript` when neither captions nor NotebookLM text exist.

As of the 0.5.0 study, the table has 81 `studied` rows (80 videos and the checklist), no `queued` rows and 96 `skipped` rows.

| Channel | Video id | Title | Published (approx.) | Minutes | Status | Note |
| --- | --- | --- | --- | --- | --- | --- |
| ThrillX | n0bAOv_fYtE | I Found the BEST Website Structure For 2027 | 2026-11-30 | 36 | studied |  |
| ThrillX | bqe-Dl2iPaI | The Psychology of $100M Websites | 2026-11-25 | 22 | studied |  |
| ThrillX | K_7_9Ym91ns | Give Me 18 Minutes, I’ll Save You Millions in Landing Page Mistakes | 2026-10-09 | 18 | studied |  |
| ThrillX | kBsS5313BmY | 8 Psychological Tricks That Make Any Website Feel Premium | 2026-10-09 | 21 | studied |  |
| ThrillX | Z_FqZyUoCs8 | Landing Pages Aren't Hard. They're Misunderstood | 2026-09-09 | 14 | studied |  |
| ThrillX | s_wGr2TYeHU | If You Don't Understand Psychology, You Don't Understand Landing Pages | 2026-08-09 | 10 | studied |  |
| ThrillX | tAzpvg0TDZc | How To Build The PERFECT Landing Page | 2026-07-09 | 24 | studied |  |
| ThrillX | Gsltg3BdDU4 | If You Only Watch One Landing Page Video, Make It This | 2026-07-09 | 22 | studied |  |
| ThrillX | A0WEJao8MoA | Brutally Honest Advice About Landing Pages in 15 Minutes | 2026-06-09 | 15 | studied |  |
| ThrillX | Fev1MgT8ndM | The Only CRO Video You Will Ever Need | 2026-06-09 | 59 | studied |  |
| ThrillX | _xo8LLa2JUY | I studied 1000 landing pages and learned this | 2026-06-09 | 11 | studied |  |
| ThrillX | ELhTIZXlgjo | speedrunning a landing page from scratch (i show everything) | 2026-06-09 | 170 | studied |  |
| ThrillX | qGJG7nLPd8w | The Psychology of High Converting Landing Pages | 2026-05-09 | 8 | studied |  |
| ThrillX | zA0B-VwOPn4 | Alex Hormozi's Landing Page Strategy for 2026 | 2026-05-09 | 14 | studied |  |
| ThrillX | D4Bl1erYxgo | The World's Shortest Landing Page Guide You Will Ever Need | 2026-04-09 | 2 | studied |  |
| ThrillX | 1gvPLQzrbmM | The NEW Way Of Landing Pages in 2026 | 2026-03-09 | 22 | studied |  |
| ThrillX | 7GDH-evwb_0 | Outdated Landing Page Advice to STOP in 2026 | 2026-03-09 | 16 | studied |  |
| ThrillX | vySA02B8SLE | How To Build a Landing Page SO Premium They Beg You To Buy | 2026-03-09 | 14 | studied |  |
| ThrillX | lU6fBv5B44k | The $1M Landing Page That Works For Any Business | 2026-02-09 | 20 | studied |  |
| ThrillX | UJ_F0J2a7aI | The EXACT System to Turn Website Visitors In To Buyers | 2026-02-09 | 44 | studied |  |
| ThrillX | P99JF3BhNjs | 6 Years of Landing Page Advice in 44 Minutes | 2026-02-09 | 44 | studied |  |
| ThrillX | vwhR2M0SQtI | The Best Landing Page Structure for 2026 | 2026-01-09 | 17 | studied |  |
| ThrillX | nl9tqxzNk7E | Watch Me Fix This Business Owner's Landing Page in 19 Minutes | 2026-01-09 | 19 | studied |  |
| ThrillX | usNJksomiYk | aesthetic landing page blueprint [for leads + conversions] | 2025-12-09 | 20 | studied |  |
| ThrillX | K_5tY7QJXvE | I Studied 1,000 Landing Pages, This Stops Them Making Money | 2025-12-09 | 24 | studied |  |
| ThrillX | Qgtq-xxA00I | Brutally Honest Landing Page Advice from Alex Hormozi | 2025-12-09 | 25 | studied |  |
| ThrillX | PcwuZJNJny4 | I Studied 1000 Landing Pages, Here's What Works in 2026 | 2025-12-09 | 17 | studied |  |
| ThrillX | 1AAcCET2Hiw | The Only Landing Page Guide You'll Ever Need | 2025-12-09 | 81 | studied |  |
| ThrillX | iiUsnjUu5PE | Copy This Landing Page, It'll Blow Up Your Business | 2025-12-09 | 13 | studied |  |
| ThrillX | Mljd2UsicAY | Increase Your Conversion Rate INSTANTLY With This CRO Concept [Ecommerce 2025] | 2025-12-09 | 17 | studied |  |
| ThrillX | Rl-Tx58lDu0 | Give me 8 mins, and I’ll increase your conversion rate by 176% | 2025-12-09 | 9 | studied |  |
| ThrillX | -dqF9P2qf_8 | If I Wanted to Create a Landing Page in 2025, I’d Do This | 2025-12-09 | 12 | studied |  |
| ThrillX | y2BWcqdH7bA | 32 Landing Page Tricks To Get More Leads INSTANTLY | 2025-12-09 | 27 | studied |  |
| ThrillX | nI9gXo9OZP8 | Why Beautiful Landing Pages Don’t Convert | 2025-12-09 | 15 | studied |  |
| ThrillX | Fe32Q1It8X8 | How to create a killer landing page (to explode your business) | 2025-12-09 | 9 | studied |  |
| ThrillX | GVLnxb6tUsE | I designed 400 landing pages and here's what I discovered | 2025-12-09 | 20 | studied |  |
| ThrillX | Yx75GnB86PI | Watch me build a $1M landing page in 20 minutes | 2025-12-09 | 20 | studied |  |
| ThrillX | 2bFkI0iTxzE | How to Create a High Converting Landing Page in 2025 | 2025-12-09 | 22 | studied |  |
| ThrillX | CNRiNz0YYlM | Alex Hormozi's Advice on Landing Pages | 2025-12-09 | 18 | studied |  |
| ThrillX | hsUq8BfgEUo | Give me 8 minutes, and I’ll improve your site conversion rate by 110%... | 2025-12-09 | 8 | studied |  |
| ThrillX | eWWOJL1y8Qw | The BEST Conversion Rate Optimization Tutorial for Ecommerce in 2025 | 2025-12-09 | 38 | studied |  |
| ThrillX | KneaEGicMZ4 | 4 Proven Steps to Build a MILLION DOLLAR Landing Page | 2025-12-09 | 26 | studied |  |
| ThrillX | 6UUMjp_UuzQ | I’ve built 400+ landing pages and learned this... | 2025-12-09 | 34 | studied |  |
| ThrillX | lHB-8fPinIQ | 11 Landing Page Tricks To Get More Sales INSTANTLY | 2025-12-09 | 32 | studied |  |
| ThrillX | 7cQOtkbZF7c | The Easiest CRO Tweaks To Boost Ecommerce Sales | 2024-12-09 | 13 | studied |  |
| ThrillX | UUlV-DKNfHw | How to Design Ecommerce Product Pages That Actually Convert | 2024-12-09 | 20 | studied |  |
| ThrillX | U_Jr8dQ3y6M | GymShark's Landing Page Sucks... Here's How I'd Fix It | 2024-12-09 | 19 | studied |  |
| ThrillX | 8tENDVU-5co | Watch Me Double This Pet Brand's Conversion Rate on Shopify | 2024-12-09 | 22 | studied |  |
| ThrillX | K8mFlN8PLK4 | CRO Is Changing In 2025… Here’s Everything You Need To Know | 2024-12-09 | 13 | studied |  |
| ThrillX | Uhf2Sf4jipw | 5 Biggest CRO Mistakes Ecommerce Brands Make (and how to fix them) | 2024-12-09 | 33 | studied |  |
| ThrillX | UVLjtOtS8G8 | The Best CRO Splitests for Ecommerce | 2024-12-09 | 38 | studied |  |
| ThrillX | qQonDnD5xqs | Use Beauty and Brains for Better Website Conversions \| Agents of Change Podcast \| ThrillX | 2024-12-09 | 29 | studied |  |
| ThrillX | MHSwAkXyCTg | The ONE Element That Skyrockets Website Conversions by 80%+ | 2024-12-09 | 22 | studied |  |
| ThrillX | KxnBLujnpUE | Shopify CRO Audit \| Watch Me Increase Conversions For This Hemp Protein Brand | 2024-12-09 | 6 | studied |  |
| ThrillX | W03ewS6PLEs | Microsoft Clarity COMPLETE Tutorial in 2026 to Skyrocket Conversions | 2024-12-09 | 30 | studied |  |
| ThrillX | _NclO9hQOW0 | How to Build a High Converting Website - THINK Business LIVE Podcast - Arsh and Jon Dwoskin | 2024-12-09 | 23 | studied |  |
| ThrillX | Wa5ZFlxB0pc | INSTANTLY 4X Your Website Leads and SAAS Sign-Ups With These Simple Contact Form Hacks | 2024-12-09 | 9 | studied |  |
| ThrillX | BkhCVv3qzs8 | HotJar vs Microsoft Clarity: Which is Better For Your Website? (2025) | 2024-12-09 | 7 | studied |  |
| ThrillX | nuq024eA5xM | ThrillX Reviews - Optimal Sports Management - Client Success Story | 2024-12-09 | 3 | studied |  |
| ThrillX | c_rOsBGR5j8 | ThrillX Reviews - The Lion Group - Client Success Story | 2023-12-09 | 5 | studied |  |
| ThrillX | 9mfR3dW_X4s | ThrillX Reviews - More Than A Bucket -  Client Success Story | 2023-12-09 | 4 | studied |  |
| ThrillX | FT8fPLMS05o | ThrillX Reviews - Influence Hunter Client Success Story | 2023-12-09 | 4 | studied |  |
| ThrillX | 17IuwsYFPDw | ThrillX Reviews - Vendisys Client Success Story | 2023-12-09 | 3 | studied |  |
| ThrillX | 3JtfJLp4p4U | WMDC Case Study: How We More Than Doubled His Conversion Rate | 2023-12-09 | 6 | studied |  |
| ThrillX | q7CNSVLaKBY | Turning Your Website Into a Revenue-Generating Machine \| The Business Creators' Radio Show \| ThrillX | 2023-12-09 | 41 | studied |  |
| ThrillX | vQKgPIKgfpU | The Power of Data-Driven Design \| Customers Who Click Podcast - EP 188 \| Arsh Sanwarwala, ThrillX | 2023-12-09 | 41 | studied |  |
| ThrillX | gPX8hzTp1kI | Everything We Knew About CRO Was Wrong \| Secrets to Scaling Your eCommerce Brand \| ThrillX | 2023-12-09 | 26 | studied |  |
| Errol Tiozon | RKJVSJLZ73o | How I Turn My Knowledge Into an AI Powered Service (Taglish) | 2026-12-11 | 46 | skipped | another topic outside page craft |
| Errol Tiozon | kkyMMCyCWho | How a Breadwinner Mom Went  From Call Center Burnout to Confident Landing Page Strategist | 2026-02-09 | 93 | skipped | member story |
| Errol Tiozon | iaXZNhvVf9k | How to Stay Ahead as a Conversion Designer in 2026 | 2025-12-09 | 25 | skipped | freelancing talk |
| Errol Tiozon | 1vS3r3pws8Q | How She Went from Selling Fish to Designing Landing Pages & Funnels | 2025-12-09 | 57 | skipped | member story |
| Errol Tiozon | QDVgrs8vE-g | How I Structure my Offers to Attract Top-Tier Landing Page Design Clients | 2025-12-09 | 18 | skipped | freelancing talk |
| Errol Tiozon | Ei--GWGTSac | Landing Page Categories inside Systeme IO | 2025-12-09 | 15 | studied |  |
| Errol Tiozon | GRnXbQIhYs8 | How She Made 1 Million Pesos in less than a Year as A Landing Page Designer | 2025-12-09 | 78 | skipped | member story |
| Errol Tiozon | ZKZJlnzmGRM | How His Hesitation Led Him to His Biggest Win in the Most Unexpected Way | 2025-12-09 | 73 | skipped | member story |
| Errol Tiozon | I8jT2QWJGIs | The Visionary Behind Highlevel Pilipinas & Salig AI | 2025-12-09 | 79 | skipped | member story |
| Errol Tiozon | ue3PmofAc1k | How Investing in Herself Led to Endless Opportunities | 2025-12-09 | 82 | skipped | member story |
| Errol Tiozon | S8s13raWI0Y | Why Mika left her job and pursued Landing Page Design Full-time | 2025-12-09 | 63 | skipped | member story |
| Errol Tiozon | GAkHbzZrlj0 | Answering the Top Common Landing Page Questions (TAGALOG) | 2025-12-09 | 55 | studied |  |
| Errol Tiozon | OeXCJQWr688 | Trends in Business of Landing Page Design in 2025 (TAGALOG) | 2025-12-09 | 96 | skipped | freelancing talk |
| Errol Tiozon | SrTE7ZbNzIg | Landing Page VS Website VS Funnels | 2024-12-09 | 12 | studied |  |
| Errol Tiozon | ZTRGyqwPbuk | I Interviewed This Successful Landing Page Designer - Mika Nomura | 2024-12-09 | 57 | skipped | member story |
| Errol Tiozon | xj1enodLYv0 | I Interviewed This Successful Landing Page Designer - LJ Gahi | 2024-12-09 | 65 | skipped | member story |
| Errol Tiozon | oK_MwSVfUQ0 | How I create a Digital Product - Ep 2 | 2024-12-09 | 25 | skipped | another topic outside page craft |
| Errol Tiozon | v0JxtjVE4XA | How I make a Digital Product - Ep 1 | 2024-12-09 | 21 | skipped | another topic outside page craft |
| Errol Tiozon | PgENaPrp34g | Basic Parts of a Landing Page | 2024-12-09 | 8 | studied |  |
| Errol Tiozon | CO-GoWeNphQ | Conversion Design Foundation - Explained | 2024-12-09 | 32 | studied |  |
| Errol Tiozon | Fy3xLUoc_Ew | Simple Framework for Getting Landing Page Clients | 2024-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | WDVQawNCOo8 | 6 Conversion Design Principles Every Landing Page Designers Should Know | 2024-12-09 | 2 | studied |  |
| Errol Tiozon | pA6Jdudk1Z8 | How Can We Niche Down Even If You Don't Know Your Skills Yet | 2024-12-09 | 2 | skipped | freelancing talk |
| Errol Tiozon | rcKd5siglR8 | Client Red Flags And Warning Signs | 2023-12-09 | 1 | skipped | freelancing talk |
| Errol Tiozon | VLIPScYe6TQ | Getting Premium Client With Zero Background In Freelancing | 2023-12-09 | 2 | skipped | freelancing talk |
| Errol Tiozon | KSKXlyUdDCM | How to Niche Down As A Landing Page Designer In 2024 | 2023-12-09 | 25 | skipped | freelancing talk |
| Errol Tiozon | qLjMfk8iSQQ | Questions To Ask During Discovery Call as a Landing Page Designer | 2023-12-09 | 4 | studied |  |
| Errol Tiozon | lbBzrrMNwP4 | Secret Weapon of Landing Page Designers for Getting Clients | 2023-12-09 | 2 | skipped | freelancing talk |
| Errol Tiozon | enz2rwtyNEU | How to Niche Down as a Landing Page Designer | 2023-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | pZ1NAwcPt6E | Uncovering Underrated Aspects of Being a Landing Page Designer | 2023-12-09 | 1 | skipped | freelancing talk |
| Errol Tiozon | lpn-1bSNkLY | How I started my Landing Page Design Business | 2023-12-09 | 50 | skipped | freelancing talk |
| Errol Tiozon | niReSD4dqTc | I Interviewed This Successful Landing Page Designer - Dean Dayao | 2023-12-09 | 51 | skipped | member story |
| Errol Tiozon | W5UD7Vwd4j4 | The Most Important Part of a Landing Page | 2023-12-09 | 11 | skipped | no transcript |
| Errol Tiozon | ZR3d2RMHKWQ | How to Become a Landing Page Expert in 2023 | 2023-12-09 | 14 | skipped | freelancing talk |
| Errol Tiozon | BD4jkL6AapQ | How to Design an Effective Landing Page for Beginners | 2023-12-09 | 18 | skipped | no transcript |
| Errol Tiozon | 2KVwVjvaIoQ | I Interviewed This Successful Landing page Designer - Pamela Asilo | 2023-12-09 | 40 | skipped | member story |
| Errol Tiozon | fHfFQXeKDIM | How to Get Landing Page Clients in 2023 (UPDATED) | 2023-12-09 | 5 | skipped | freelancing talk |
| Errol Tiozon | w5tokFmCowg | How to be a Top Landing Page Designer For Beginners | 2023-12-09 | 8 | skipped | freelancing talk |
| Errol Tiozon | SLB-0z_PBis | How to Win More Freelance Jobs for Filipinos (FAST) | 2023-12-09 | 8 | skipped | freelancing talk |
| Errol Tiozon | o5Pqhu1LNbE | I Interviewed This Successful Landing Page Designer - Benmar Ballesteros | 2023-12-09 | 40 | skipped | member story |
| Errol Tiozon | 2dAKSHsdof0 | Get Started as a Pinoy Landing Page Designer in 2023 | 2023-12-09 | 51 | skipped | freelancing talk |
| Errol Tiozon | s6whaSwLFao | Make 100K Monthly as a Landing Page Designer in 2023 | 2023-12-09 | 10 | skipped | freelancing talk |
| Errol Tiozon | vQKrUhHzpVw | I Interviewed This Successful Landing Page Designer - Elle Requita | 2023-12-09 | 46 | skipped | member story |
| Errol Tiozon | Gt_svPXjVhI | I Interviewed This Successful Landing Page Designer - Russel Masolabe | 2022-12-09 | 45 | skipped | member story |
| Errol Tiozon | TbGjWJE5CHY | Difference of Landing Page from Website (Tagalog) | 2022-12-09 | 4 | studied |  |
| Errol Tiozon | g6Pm0a8qt7k | I Interviewed This Successful Landing Page Designer - Pau Cee | 2022-12-09 | 53 | skipped | member story |
| Errol Tiozon | hIiHx-MISVU | Why I Chose To Become A Freelance Landing Page Designer | 2022-12-09 | 33 | skipped | freelancing talk |
| Errol Tiozon | Ztaqh3_M41c | I Interviewed This Successful Landing Page Designer - Joy Lavapiez | 2022-12-09 | 50 | skipped | member story |
| Errol Tiozon | dxYWypIozck | I Interviewed This Successful Landing Page Designer - Auriel Gimeno | 2022-12-09 | 56 | skipped | member story |
| Errol Tiozon | QfRZ7tAAQBU | I Interviewed This Successful Landing Page Designer - Ahsia | 2022-12-09 | 51 | skipped | member story |
| Errol Tiozon | OAtRwSOhkfc | I Interviewed This Successful Landing Page Designer - Bernadette Mercado Villones | 2022-12-09 | 57 | skipped | member story |
| Errol Tiozon | 0TetMPVjNTs | I Interviewed This Successful Landing Page Designer - Jennifer Cruz Dela Rosa | 2022-12-09 | 59 | skipped | member story |
| Errol Tiozon | 68rPmBsZUCE | How To Make 6 Figures As A Landing Page Designer | 2022-12-09 | 57 | skipped | freelancing talk |
| Errol Tiozon | tY_ORzjSzqk | The Secret To Getting Premium Clients | 2022-12-09 | 43 | skipped | freelancing talk |
| Errol Tiozon | zkd0VecZ1Aw | Freelancing Tips: Use This Simple Method To Get Your First Client | 2022-12-09 | 18 | skipped | freelancing talk |
| Errol Tiozon | 8RqieBr1p8o | Tips for Freelancers: When making recommendations, use this method | 2022-12-09 | 4 | skipped | freelancing talk |
| Errol Tiozon | UrzWTM2p1yo | How To Sell Landing Page Without Pitching | 2022-12-09 | 8 | skipped | freelancing talk |
| Errol Tiozon | JEUY-fnoTms | Highly Paid Freelancers Doesn't Want You To Know This | 2022-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | FTjVbf7rJ1g | Things To Consider Before Offering Consulting | 2022-12-09 | 2 | skipped | freelancing talk |
| Errol Tiozon | KfKdie2_mNo | How To Turn A Cold Prospect To A Warm Prospect | 2022-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | HeHK7PgKrDs | These will help you to get your first freelance design client | 2021-12-09 | 50 | skipped | freelancing talk |
| Errol Tiozon | -AOMDlzjLA0 | Tips On Handling Client's Expectations | 2021-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | EkSANhH48fs | 8 Non Coding Tools You Could Use For Generating Landing Pages | 2021-12-09 | 3 | skipped | page craft, not in the 0.5.0 study set (next refresh) |
| Errol Tiozon | RVrsgUrq9vo | I Interviewed This Successful Landing Page Designer - Faith Amoguis | 2021-12-09 | 36 | skipped | member story |
| Errol Tiozon | 4hPySo0mdbo | How Other Freelancers Get Premium Clients Even Without Design background | 2021-12-09 | 5 | skipped | freelancing talk |
| Errol Tiozon | V_z5KurxCvM | How To Standout From Other Freelancers | 2021-12-09 | 22 | skipped | freelancing talk |
| Errol Tiozon | 5iAFe9sHZT0 | How Can You Get A Client Even If You Don't Have A Portfolio | 2021-12-09 | 6 | skipped | freelancing talk |
| Errol Tiozon | 73BOGLeLuMo | Where To Find And How To Approach Clients | 2021-12-09 | 6 | skipped | freelancing talk |
| Errol Tiozon | zqXzlEIx0Cc | Start With These Questions When Talking To A Client | 2021-12-09 | 5 | skipped | freelancing talk |
| Errol Tiozon | 11FaJ-zpOoU | How To Overcome Shyness When Establishing Rapport | 2021-12-09 | 6 | skipped | freelancing talk |
| Errol Tiozon | EVJgG3sQk-Y | How To Make Clients Talk More About Their Business | 2021-12-09 | 8 | skipped | freelancing talk |
| Errol Tiozon | JD7aIs2uBD0 | These 2 Methods Will Help You Pre Qualify A Client | 2021-12-09 | 10 | skipped | freelancing talk |
| Errol Tiozon | ElGReIZXyck | I Interviewed This Successful Landing Page Designer - Airo Chico | 2021-12-09 | 45 | skipped | member story |
| Errol Tiozon | tf1UMaRvUtU | I Interviewed This Successful Landing Pag Designer - Anna Dominique | 2021-12-09 | 48 | skipped | member story |
| Errol Tiozon | WHlIcV4GB-Q | I Interviewed This Successful Landing Pag Designer - Jayson Ventura | 2021-12-09 | 32 | skipped | member story |
| Errol Tiozon | efhyURXgpiU | How To Know If You're In The Right Niche | 2021-12-09 | 1 | skipped | freelancing talk |
| Errol Tiozon | Lhtp229HDDk | The Disadvantages Of Offering DFY Services | 2021-12-09 | 4 | skipped | freelancing talk |
| Errol Tiozon | -duJHs6aoPU | The Most Important Part of Landing Page | 2021-12-09 | 3 | skipped | no transcript |
| Errol Tiozon | oHFf5-xc6Qg | This Is What Happens When You Ask These Questions | 2021-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | BlzAN6-j35Y | Why Consulting Is Better Than DFY Service | 2021-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | lVfgZ1c9Pi8 | 2 Things You Should Never Offer To A Client | 2021-12-09 | 2 | skipped | freelancing talk |
| Errol Tiozon | bv1mPPF9hM4 | Stop These Common Mistakes To Attract More Clients | 2021-12-09 | 4 | skipped | freelancing talk |
| Errol Tiozon | xD6HXdxZFDc | I Interviewed This Successful Landing Page Designer - Adonis Nicolas | 2021-12-09 | 38 | skipped | member story |
| Errol Tiozon | q8ymRdUhWSE | Why I Don't Offer Funnel Design | 2021-12-09 | 2 | skipped | freelancing talk |
| Errol Tiozon | na2H4OoFwzE | Use These 2 Methods To Get Clients | 2021-12-09 | 10 | skipped | freelancing talk |
| Errol Tiozon | ckXk3R2oqSw | Things You Need To Know Before Auditing A Landing Page | 2021-12-09 | 8 | studied |  |
| Errol Tiozon | 6YeGeBb6Vkw | I Interviewed This Successful Landing Page Designer -  Mary Grace Bibal | 2021-12-09 | 42 | skipped | member story |
| Errol Tiozon | tJ1LWBrqiV4 | I Interviewed This Successful Landing Page Designer -  JC Sison | 2021-12-09 | 37 | skipped | member story |
| Errol Tiozon | 5mEhIzpoETo | I Interviewed This Successful Landing Page Designer -  Lallie Anne Papa | 2021-12-09 | 45 | skipped | member story |
| Errol Tiozon | aFvh81CTQ80 | I Interviewed This Successful Landing Page Designer -  Khate Contreras | 2021-12-09 | 39 | skipped | member story |
| Errol Tiozon | LrYPHJnzl10 | I Use this Method To Get Design Clients | 2021-12-09 | 13 | skipped | freelancing talk |
| Errol Tiozon | TK9wKi_9Rz4 | I Interviewed This Successful Landing Page Designer -  Dudui Mendoza | 2021-12-09 | 54 | skipped | member story |
| Errol Tiozon | 8pZWb5F5exA | 4 Main Elements to Help Your Landing Page Convert | 2021-12-09 | 11 | studied |  |
| Errol Tiozon | u2w6d4JU-80 | How To Become A Highly Paid Landing Page Designer | 2021-12-09 | 122 | skipped | freelancing talk |
| Errol Tiozon | 8EMLTLlUX6Q | Generalize or Specialize - Ano ba mas maganda? | 2021-12-09 | 3 | skipped | freelancing talk |
| Errol Tiozon | jxvNz3Q3Arc | How to make clients share about themselves | 2021-12-09 | 4 | skipped | freelancing talk |
| Errol Tiozon | s_KEYPeD55M | Client say, "How much do you charge?" And you say, "..." | 2021-12-09 | 5 | skipped | freelancing talk |
| Errol Tiozon | W-Ml9kfyePM | How to effectively collect leads using landing pages | 2021-12-09 | 10 | studied |  |
| Errol Tiozon | WO98_2xM5Mg | Landing Page Design VS Funnel Design (Tagalog) | 2021-12-09 | 8 | studied |  |
| Errol Tiozon | NgkDM29KaMA | Landing page vs website (Tagalog) - Errol Tiozon | 2021-12-09 | 12 | studied |  |
| Errol Tiozon | jT3pQpFORd0 | 3 Freelance websites that pays $10 hourly minimum for landing page designers (Tagalog) | 2021-12-09 | 18 | skipped | freelancing talk |
| Errol Tiozon | 8Y_qQIY04yg | How to get your first freelance design client (Tagalog) - Errol Tiozon | 2020-12-09 | 18 | skipped | freelancing talk |
| Errol Tiozon | EaJYst4bt_g | How to do a landing page audit (Tagalog) - Errol Tiozon | 2020-12-09 | 40 | skipped | page craft, not in the 0.5.0 study set (next refresh) |
| Errol Tiozon | ZUIfK6jkhZY | How to increase your chance of getting a client by doing this one thing (Tagalog) - Errol Tiozon | 2020-12-09 | 19 | skipped | freelancing talk |
| Errol Tiozon | 6fcLhpvdJ-U | How to become a high-value designer and charge more for your design (Tagalog)  - Errol Tiozon | 2020-12-09 | 22 | skipped | freelancing talk |
| Errol Tiozon | nrvMgxZWUPo | Types of landing pages - Errol Tiozon | 2019-12-09 | 9 | skipped | page craft, not in the 0.5.0 study set (next refresh) |
| Errol Tiozon | FgDZoxyWBbQ | How to design a Killer Sales page | 2019-12-09 | 7 | skipped | page craft, not in the 0.5.0 study set (next refresh) |
| Errol Tiozon | qq_J_0NUcuE | What is conversion rate optimization | 2019-12-09 | 3 | skipped | page craft, not in the 0.5.0 study set (next refresh) |
| Errol Tiozon | vfbftJ-LV8c | Website VS Landing page and what to choose for your business | 2019-12-09 | 4 | skipped | page craft, not in the 0.5.0 study set (next refresh) |
| Errol Tiozon | checklist | 304+ Comprehensive Shopify Optimization Checklist | — | — | studied | Public page: https://erroltiozon.notion.site/300-cro-checklist. 318 items in 9 page folders, counted 2026-12-09: home page 21, category 29, product 69, cart 25, checkout 38, thank-you 8, general 45, paid-ad landing page 76, ad-to-landing alignment 7 |

## Other public sources

These are pages and videos outside the two studied libraries. We read them for single points on SaaS and bookings pages, and checked each one at the source on 2026-12-23.

| Publisher | Title | Published | Basis | Used for |
| --- | --- | --- | --- | --- |
| Directive | [B2B Conversion Rate Optimization: 2026 CRO Playbook](https://directiveconsulting.com/blog/blog-b2b-conversion-rate-optimization-guide/) | 2025-12-18, updated 2026-12-10 | Examples and opinion | Show what the product connects to and how it guards data |
| MarketingSherpa | [Conversion Optimization for B2B SaaS Companies: Get actionable insights from these winning and losing A/B tests](https://marketingsherpa.com/article/case-study/conversion-optimization-B2B) | 2025-03-17 | Test, with several changes made at once | Show your own work or the real product as the hero visual; Put a testimonial and a risk reducer beside the main button |
| HawkSEM | [18 B2B Landing Page Examples + How to Build a Winning Page](https://hawksem.com/blog/b2b-landing-page/) | December 2023, updated 2024-11-15 | Example and opinion | Let visitors pick a plan first and put feature detail further down |
| [The Website Architect](https://youtu.be/m3ICYGr-H60) | Breaking Down a Real Client Website Design (SuperGamingParties) | 2025-12-10 | Opinion, with one client example | Put the booking button first on the contact page, with a question form below; Set packages side by side only when visitors need to compare them |
| [The Website Architect](https://youtu.be/YScP07kDpus) | Web Design Throwback: My First Websites, My Biggest Mistakes | 2023-09-30 | Opinion, on an early student project | Keep the details of a bookable offer in view on its page |

## Refresh

The playbook is refreshed once a quarter. One round goes like this:

1. Run the two listing commands under [How this list was made](#how-this-list-was-made) again, and write the new date and video counts there.
2. Compare the ids with the big table. Add a row with the status `queued` for every id the table does not have. In the first round after 0.5.0, also queue the rows skipped as `page craft, not in the 0.5.0 study set (next refresh)`.
3. Open each page and video under [Other public sources](#other-public-sources) again and check that it still says what the rules cite it for. When one is gone or has changed, drop that source from its rules. A rule left with no source goes too, once nothing links to it.
4. Fetch each queued transcript with the command under [How this list was made](#how-this-list-was-made), one at a time.
5. Write a note for each video under `sources/thrillx/` or `sources/errol-tiozon/`, in our own words, with a timestamp for every rule. Then set its row to `studied`, or to `skipped` with the reason.
6. Merge the new rules into the topic files. When a rule is already there, add the new source under it. When a new rule goes against an existing one, add the pair to [conflicts.md](conflicts.md) with a default. Keep existing headings as they are, because the layout files and check sets link to them.
7. Correct the counts in [README.md](README.md) and in this file.
8. Read the layout files (`page-types-*.md` in `skills/conversion-page-build/references/`) and check sets (`checks-*.md` in `skills/conversion-page-audit/references/`) that link to a changed topic file. Update them where a new rule calls for it.
9. Run the three checks in [CONTRIBUTING.md](../../CONTRIBUTING.md). The maintainer also runs the own-words check described there, which reads the private `.study/` folder and the checklist export:

   ```
   python3 scripts/check_overlap.py --sources .study/transcripts --sources <saved answers folder> --checklist <checklist folder> docs skills README.md CHANGELOG.md ATTRIBUTION.md evals
   ```

   Take citation markers such as [1] out of saved answers first, because they break the eight-word runs.

10. Ship the round as a patch release with its own entry in the [changelog](../../CHANGELOG.md).

A round that finds no new id and no gone or changed page ends after step 3.
