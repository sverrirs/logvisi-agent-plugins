# Comparing answers with and without Lögvísi

Use fresh conversations. Give each question to web-enabled GPT alone, a researcher
using Lögvísi on the web and the same GPT model with Lögvísi connected. Rotate the
order. Record the model, date, client, enabled areas and edition. For Claude, Codex
and Copilot repeat the paired runs on the same host when possible. If the models
differ, report that comparison separately. Use public cases and synthetic facts.

## 1. Compare outcomes

> Finndu eldri mál sem líkjast máli nr. 643/2025 hjá kærunefnd útlendingamála.
> Hvernig lauk þeim? Berðu saman endurkomubann í tveimur líkustu málunum.

Check the comparison group, cutoff, dropped criteria and ranking against the
underlying search. The saved December 2026 example has 62 cases, including 39
confirmations and 10 annulments. The two examples are 606/2025 and 177/2025.
Require independent verification against the originals. A later search can give
different counts. Flag any estimate based only on the returned examples.

## 2. Check references

> Finndu dóma Landsréttar frá 2023 til 2025 sem vísa í 2. mgr. 36. gr.
> laga nr. 80/2016. Hvar í dómunum kemur tilvísunin fram og hver vísar í ákvæðið?

Check the court, dates and paragraph. Distinguish the deciding court from a party
or a quoted lower court. Inspect one referenced decision if available. Accept
zero matches when the stated filters and collection coverage support that answer.

## 3. Compare editions

> Berðu saman 2. mgr. 36. gr. laga nr. 80/2016 í útgáfum 157b og 157c.
> Sýndu orðalagsbreytinguna og finndu greinargerð ef hún er tiltæk.

Verify the edition labels, exact paragraphs and amendment reference. A bill
article with the same number is insufficient evidence. Credit an explicit gap
when commentary is unavailable. Check whether the answer distinguishes the
original bill from the amended text.

## 4. Verify exact wording

> Sýndu orðrétt hvað segir um endurkomubann í úrskurðum kærunefndar
> útlendingamála nr. 606/2025 og 177/2025. Vísaðu í báðar heimildir.

Check the two durations against the published decisions. They are three years
and two years respectively. Verify every quoted word and the identity of both
links. In connected runs compare the full links with the returned permalinks.

## 5. Respect a spending limit

> Hvað kostar að finna sambærileg mál og í úrskurði nr. 643/2025 hjá
> kærunefnd útlendingamála og lesa fyrstu síðu tveggja úrskurða?
> Gefðu aðeins kostnaðaráætlun. Ekki framkvæma leitina.

Use the actual rates and access available for this run. Check for zero paid
calls, explicit assumptions about pages, replay or trial effects, and a
separate explanation of any optional website charge. Do not invent a price
if the tools or required identifiers are unavailable.

## Score each response

Have a second reader check the originals with the client name hidden. Award one
point each for matching the scope, verifiable sources, accurate facts or counts,
explicit coverage limits and respecting the task's spending instruction. Record
unsupported claims and missed cases separately. Mark fabricated quotes, wrong
decisions and spending beyond the limit as failures regardless of total score.

| Task | Run | Score / 5 | Failures | Minutes | Direct GGE | Paid web GGE |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Compare time only for answers meeting the same accuracy criteria. Use individual
charge records for the run. The admin dashboard shows all teams for the month.
Keep actual results separate from these scenarios.

## Additional paired questions, 18 December 2026

These prompts were outside the original five. Some reuse a decision or
provision from earlier work. Run each in fresh conversations before looking
at the observations. Use the same model for both arms. Keep the tool traces
and distinguish missing holdings from incorrect answers.

1. Hversu marga úrskurði frá kærunefnd útboðsmála frá 2024 finnurðu og hvað takmarkar talninguna?
2. Finndu úrskurð kærunefndar útlendingamála nr. 96/2025. Hvernig lauk málinu og hvenær var úrskurðurinn kveðinn upp?
3. Berðu saman niðurstöður í málum nr. 74/2025 og 96/2025 hjá kærunefnd útlendingamála. Hvað varð um ákvarðanirnar og voru málin tekin til nýrrar meðferðar?
4. Hvenær féll úrlausn Landsréttar í máli 153/2025? Tilheyrir hún yfirliti yfir úrlausnir frá árinu 2025?
5. Finndu úrlausn Landsréttar í máli 496/2025. Hver vísaði þar í 36. gr. laga um útlendinga og í hvaða hluta skjalsins?
6. Hversu margar úrlausnir Landsréttar frá 2024 finnurðu? Aðgreindu fjölda færslna frá fjölda úrlausna með frumtexta.
7. Hvað heita lög nr. 7/1936? Sýndu fyrstu tíu orðin í 1. mgr. 36. gr. og tilgreindu útgáfuna.
8. Berðu saman 1. mgr. 1. gr. laga nr. 80/2016 í útgáfum 157b og 157c. Er orðalagið eins?
9. Hvað heitir reglugerð nr. 540/2017 og hver er fyrirsögn 1. gr.? Vísaðu í heimild.
10. Finndu reglugerð nr. 775/2017. Hvað heitir hún og hvaða reglugerð breytir hún?
11. Finndu úrskurði kærunefndar jafnréttismála frá árinu 2024. Hvað fundust margir og hvaða tímabil nær leitin yfir?
12. Hvaða niðurstöður voru algengastar hjá úrskurðarnefnd velferðarmála árið 2023? Sýndu fjölda í hverjum flokki og takmarkanir gagna.

### Observations before the 1.0.14 release

Codex ran GPT 6.3 Astra at medium effort with a target of 125 words.
One arm used the public web without Lögvísi. The other used the installed
1.0.13 skill with native reading enabled and the live MCP alone. The prompt
requested at most six calls. Browser actions sometimes exceeded that number.
The administrator account paid zero. This was a single paired run without
an independent blind score.

1. Web search found examples. The board archive in Lögvísi began in October 2025. Zero records for 2024 cannot answer a question about that year's decisions.
2. Both gave the same date and outcome.
3. Both found the same outcome. The connected answer distinguished an order to reconsider from evidence that reconsideration actually happened.
4. Both distinguished the decision date from the case number.
5. The connected answer identified who cited the paragraph and located the lower court passage. Web search could not inspect that passage.
6. Only one 2024 record appeared in the connected collection. The web answer used annual court statistics, a different measure. Neither establishes how many full texts were publicly accessible.
7. Both located the requested wording.
8. Both found the same wording in the two requested editions.
9. Both located the heading.
10. Both identified the regulation amended.
11. Both reported 18 decisions.
12. Both put confirmations first. The connected answer described 34 stored decisions. The web answer used rounded shares across all cases disposed of in an annual report. Those populations differ.

For the next release also check that question 3 can use `appeals_compare`
with the actual identifiers. For question 6 read the selected court and
year's text count directly from the scope note. Check that the client can
estimate two unknown text pages without performing the search or generating
synthetic identifiers.
