# Story Scout run for issue #8 (17 Dec 2026)

Task: find more ARK stories, try to find a funny one, run past Codex.

## What happened

- **Steam and Dododex could not be read this run.** Both hosts are blocked for this scheduled run's network, so no new posts could be opened and read in full. Scripts are only written from posts that were read, so no new story was added to the shortlist.
- **Codex review could not run.** Codex CLI needs the owner to approve a sign-in code in their browser each time the workspace is rebuilt, which an unattended run cannot do. The existing Codex ranking (8 Steam stories) already names a best comedy pick, so this run used that.

## Funny pick: "Doom on you"

Codex ranked it the best comedy candidate (35/40): a new player kills himself on a bronto's tail, then accidentally kills his own first dodo within ten minutes, then drowns chasing a supply drop. Ends with a new dodo, Doris.

Draft script: `shorts/template/stories/doomonyou.json` (about 165 words). It follows Codex's notes: keep the dodo as the centre, and keep drowning separate from the megalodon. It is marked DRAFT because the original post still needs a re-read to check the details listed in its `notes`.

Runner-up for a very short Short (20-30 s): "Frog vs storage" (Moe Trismegistus on Steam).

## New source leads to open when the hosts are allowed

- **Dododex user stories**, which have a "funny" list per creature, e.g. dodo funny tips and stories at dododex.com/tips/dodo/funny/. Credit is by Dododex username.
- **Steam thread "Funny Ark Stories"**: https://steamcommunity.com/app/346110/discussions/0/523890681419911954 (one reply has two new players fighting over a dodo corpse on a beach).

## What the owner needs to do

1. Say whether "Doom on you" is the funny one to make. If yes, the Story Scout re-reads the post and finalises the script, then Codex reviews it once Codex is signed in again.
2. To let future runs read new stories, allow `steamcommunity.com` and `www.dododex.com` in the cloud environment's network settings, or paste the post text into the issue.
