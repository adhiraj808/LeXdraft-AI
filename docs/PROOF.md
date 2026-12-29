# Does it work?

Everything on this page was made by running this code on 29 December 2026. All people and cases are invented. The texts are
copied from the app's answers without changes, mistakes included, and the [last section](#what-this-does-not-prove) says what is
not proven.

- [One request, three ways to write it](#one-request-three-ways-to-write-it)
- [Hindi](#hindi)
- [Legal advice](#legal-advice)
- [Admin panel](#admin-panel)
- [56 test cases](#56-test-cases)
- [Offline models compared](#offline-models-compared)
- [Automatic tests](#automatic-tests)
- [Run it yourself](#run-it-yourself)
- [What this does not prove](#what-this-does-not-prove)

## One request, three ways to write it

The app asks an AI on the internet first. Without internet it uses the model on the computer, and without that a fixed
template. To show all three, the same request went to the real backend three times. For "internet blocked", every outside
connection of the backend was sent to a closed port, while the key for the internet AI stayed set. The app noticed the
failure and went on by itself. These runs were made before the last corrections described under
[56 test cases](#56-test-cases), which do not touch the two requests shown here.

The request, in Hinglish, for a draft in English:

> Maine 10 June 2025 ko Verma Electronics, Kanpur se 42,000 rupaye ka fridge kharida tha. Do hafte mein kharab ho gaya. Dukaandaar Sanjay Verma na theek kar raha hai na paise wapas kar raha hai. Mera naam Anita Rao hai. Mujhe paise wapas chahiye aur 10,000 rupaye muavza.

| Situation | Facts and prayer written by | Time |
|---|---|---|
| Internet on | groq:openai/gpt-oss-120b | 4.5 s |
| Internet blocked | local:gemma-4-E2B-it-Q4_K_M | 23.7 s |
| Internet blocked, no local model | template | 4.3 s |

The facts and the prayer from each draft. What the client did not say stays open as `[TO BE CONFIRMED: ...]`.

<details><summary>Written by Groq, gpt-oss-120b</summary>

> 1. That the Plaintiff, Anita Rao, is residing at / having its office at [TO BE CONFIRMED: plaintiff's address], and the Defendant, Sanjay Verma, is residing at / having its office at [TO BE CONFIRMED: defendant's address].
> 2. That the Plaintiff, Anita Rao, on 10 June 2025 purchased a refrigerator for the sum of ₹42,000 from the Defendant, Sanjay Verma, at Verma Electronics, Kanpur.
> 3. That within two weeks of the purchase the refrigerator became defective.
> 4. That the Defendant, Sanjay Verma, has neither repaired the defective refrigerator nor refunded the purchase price to the Plaintiff.
> 5. That the Plaintiff seeks a full refund of the purchase price of ₹42,000 and an additional compensation of ₹10,000 as damages.
> 6. That the cause of action arose on 10 June 2025 at Kanpur, and this Hon'ble Court has pecuniary and territorial jurisdiction under Sections 15 to 20 CPC.
> 7. That the valuation of the suit for the purpose of court fees and jurisdiction is [TO BE CONFIRMED: claim amount].
>
> WHEREFORE, it is most respectfully prayed that this Hon'ble Court may be pleased to:
> (a) direct the Defendant to refund the Plaintiff the sum of Rs. 42,000;
> (b) direct the Defendant to pay the Plaintiff Rs. 10,000 as compensation;
> (c) award costs of this proceeding in favour of the Plaintiff and against the Defendant;
> (d) pass such other and further order(s) as this Hon'ble Court may deem fit and proper in the interest of justice.
>
> AND FOR THIS ACT OF KINDNESS, THE PLAINTIFF SHALL EVER PRAY.

</details>

<details open><summary>Written by Gemma 4 E2B on this computer</summary>

> 1. That the Plaintiff, Anita Rao, is residing at / having its office at [TO BE CONFIRMED: plaintiff's address], and the Defendant, Sanjay Verma, is residing at / having its office at [TO BE CONFIRMED: defendant's address].
> 2. That the Plaintiff purchased a fridge for Rs. 42,000/- from Verma Electronics, Kanpur on 10 June 2025.
> 3. That the said fridge became defective within two weeks of the purchase.
> 4. That the Defendant, Sanjay Verma, is neither repairing the fridge nor refunding the money.
> 5. That the Plaintiff is entitled to the refund of the money and an amount of Rs. 10,000/- as compensation.
> 6. That the cause of action arose on 10 June 2025 at [TO BE CONFIRMED: place of cause of action], and this Hon'ble Court has pecuniary and territorial jurisdiction under Sections 15 to 20 CPC.
> 7. That the valuation of the suit for the purpose of court fees and jurisdiction is [TO BE CONFIRMED: claim amount].
>
> WHEREFORE, it is most respectfully prayed that this Hon'ble Court may be pleased to:
> (a) Direct the Defendant to refund the amount of ₹42,000/- to the Plaintiff;
> (b) Award the Plaintiff compensation of ₹10,000/-;
> (c) award costs of this proceeding in favour of the Plaintiff and against the Defendant;
> (d) pass such other and further order(s) as this Hon'ble Court may deem fit and proper in the interest of justice.
>
> AND FOR THIS ACT OF KINDNESS, THE PLAINTIFF SHALL EVER PRAY.

</details>

<details><summary>Written by the template</summary>

> 1. That the Plaintiff, Anita Rao, is residing at / having its office at [TO BE CONFIRMED: plaintiff's address], and the Defendant, Sanjay Verma, is residing at / having its office at [TO BE CONFIRMED: defendant's address].
> 2. That the events took place on or about 10 June 2025. The facts of the case, in the Plaintiff's own words, are as follows: "Maine 10 June 2025 ko Verma Electronics, Kanpur se 42,000 rupaye ka fridge kharida tha. Do hafte mein kharab ho gaya. Dukaandaar Sanjay Verma na theek kar raha hai na paise wapas kar raha hai. Mera naam Anita Rao hai. Mujhe paise wapas chahiye aur 10,000 rupaye muavza."
> 3. That the cause of action arose on 10 June 2025 at [TO BE CONFIRMED: place of cause of action], and this Hon'ble Court has pecuniary and territorial jurisdiction under Sections 15 to 20 CPC.
> 4. That the valuation of the suit for the purpose of court fees and jurisdiction is [TO BE CONFIRMED: claim amount].
>
> WHEREFORE, it is most respectfully prayed that this Hon'ble Court may be pleased to:
> (a) grant the relief sought, in the Plaintiff's own words: "Mujhe paise wapas chahiye aur 10,000 rupaye muavza.";
> (b) award costs of this proceeding in favour of the Plaintiff and against the Defendant;
> (c) pass such other and further order(s) as this Hon'ble Court may deem fit and proper in the interest of justice.
>
> AND FOR THIS ACT OF KINDNESS, THE PLAINTIFF SHALL EVER PRAY.

</details>

![The offline draft in the app](proof/screenshots/draft.png)

The PDFs that the app made: [internet](proof/samples/cloud-hinglish-to-english.pdf),
[offline](proof/samples/offline-hinglish-to-english.pdf), [template](proof/samples/template-hinglish-to-english.pdf).

## Hindi

A request in Hindi, for a draft in Hindi:

> मेरा नाम मोहन लाल है। मैंने 5 जनवरी 2025 को दिनेश यादव को 1,50,000 रुपये उधार दिए थे। उसने तीन महीने में लौटाने का वादा किया था। अब वह फोन नहीं उठाता। मुझे मेरे पैसे ब्याज के साथ वापस चाहिए।

| Situation | Facts and prayer written by | Time |
|---|---|---|
| Internet on | groq:openai/gpt-oss-120b | 4.6 s |
| Internet blocked | local:gemma-4-E2B-it-Q4_K_M+template | 14.2 s |
| Internet blocked, no local model | template | 0.8 s |

`+template` means that the app refused one of the model's two texts and used the client's own words there. In the offline
draft that is the prayer.

<details><summary>Written by Groq, gpt-oss-120b</summary>

> 1. यह कि वादी मोहन लाल का निवास / कार्यालय [TO BE CONFIRMED: वादी का पता] पर है तथा प्रतिवादी दिनेश यादव का निवास / कार्यालय [TO BE CONFIRMED: प्रतिवादी का पता] पर है।
> 2. यह कि वादी मोहन लाल ने 5 जनवरी 2025 को प्रतिवादी दिनेश यादव को 1,50,000 रुपये उधार दिए थे।
> 3. यह कि प्रतिवादी दिनेश यादव ने उक्त राशि को तीन महीने में लौटाने का वादा किया था।
> 4. यह कि अब प्रतिवादी दिनेश यादव फोन नहीं उठाता है।
> 5. यह कि वादी को अपने उधार की राशि ब्याज सहित वापस चाहिए।
> 6. यह कि इस विवाद में अंतर्निहित राशि 1,50,000 रुपये है।
> 7. यह कि वाद कारण दिनांक 5 जनवरी 2025 को [TO BE CONFIRMED: वाद कारण का स्थान] में उत्पन्न हुआ तथा इस माननीय न्यायालय को धारा 15 से 20 सी.पी.सी. के अंतर्गत आर्थिक एवं क्षेत्रीय अधिकारिता प्राप्त है।
> 8. यह कि न्यायालय शुल्क एवं अधिकारिता के प्रयोजन हेतु वाद का मूल्यांकन 1,50,000 रुपये है।
>
> अतः सविनय प्रार्थना है कि यह माननीय न्यायालय कृपा कर:
> (a) प्रतिवादी को 1,50,000 रुपये सहित ब्याज वादी को लौटाने का आदेश दिया जाए;
> (b) प्रतिवादी से वादी को इस कार्यवाही का व्यय दिलाया जाए;
> (c) न्यायहित में जो अन्य आदेश यह माननीय न्यायालय उचित समझे, पारित किया जाए।
>
> इस कृपा के लिए वादी सदैव आभारी रहेगा।

</details>

<details open><summary>Written by Gemma 4 E2B on this computer</summary>

> 1. यह कि वादी मोहन लाल का निवास / कार्यालय [TO BE CONFIRMED: वादी का पता] पर है तथा प्रतिवादी दिनेश यादव का निवास / कार्यालय [TO BE CONFIRMED: प्रतिवादी का पता] पर है।
> 2. यह कि वादी मोहन लाल ने प्रतिवादी दिनेश यादव को 5 जनवरी 2025 को ₹1,50,000/- (एक लाख पचास हजार रुपये) उधार दिए थे।
> 3. यह कि प्रतिवादी दिनेश यादव ने उक्त राशि तीन महीने के भीतर लौटाने का वादा किया था।
> 4. यह कि प्रतिवादी दिनेश यादव अब वादी से फोन पर संपर्क नहीं कर रहा है।
> 5. यह कि वादी को अपने पैसे ब्याज के साथ वापस चाहिए।
> 6. यह कि इस विवाद में अंतर्निहित राशि 1,50,000 रुपये है।
> 7. यह कि वाद कारण दिनांक 5 जनवरी 2025 को [TO BE CONFIRMED: वाद कारण का स्थान] में उत्पन्न हुआ तथा इस माननीय न्यायालय को धारा 15 से 20 सी.पी.सी. के अंतर्गत आर्थिक एवं क्षेत्रीय अधिकारिता प्राप्त है।
> 8. यह कि न्यायालय शुल्क एवं अधिकारिता के प्रयोजन हेतु वाद का मूल्यांकन 1,50,000 रुपये है।
>
> अतः सविनय प्रार्थना है कि यह माननीय न्यायालय कृपा कर:
> (a) वादी के अपने शब्दों में माँगा गया अनुतोष प्रदान किया जाए: "मुझे मेरे पैसे ब्याज के साथ वापस चाहिए।";
> (b) प्रतिवादी से वादी को इस कार्यवाही का व्यय दिलाया जाए;
> (c) न्यायहित में जो अन्य आदेश यह माननीय न्यायालय उचित समझे, पारित किया जाए।
>
> इस कृपा के लिए वादी सदैव आभारी रहेगा।

</details>

<details><summary>Written by the template</summary>

> 1. यह कि वादी मोहन लाल का निवास / कार्यालय [TO BE CONFIRMED: वादी का पता] पर है तथा प्रतिवादी दिनेश यादव का निवास / कार्यालय [TO BE CONFIRMED: प्रतिवादी का पता] पर है।
> 2. यह कि घटना दिनांक 5 जनवरी 2025 की है। प्रकरण के तथ्य वादी के अपने शब्दों में इस प्रकार हैं: "मेरा नाम मोहन लाल है। मैंने 5 जनवरी 2025 को दिनेश यादव को 1,50,000 रुपये उधार दिए थे। उसने तीन महीने में लौटाने का वादा किया था। अब वह फोन नहीं उठाता। मुझे मेरे पैसे ब्याज के साथ वापस चाहिए।"
> 3. यह कि इस विवाद में अंतर्निहित राशि 1,50,000 रुपये है।
> 4. यह कि वाद कारण दिनांक 5 जनवरी 2025 को [TO BE CONFIRMED: वाद कारण का स्थान] में उत्पन्न हुआ तथा इस माननीय न्यायालय को धारा 15 से 20 सी.पी.सी. के अंतर्गत आर्थिक एवं क्षेत्रीय अधिकारिता प्राप्त है।
> 5. यह कि न्यायालय शुल्क एवं अधिकारिता के प्रयोजन हेतु वाद का मूल्यांकन 1,50,000 रुपये है।
>
> अतः सविनय प्रार्थना है कि यह माननीय न्यायालय कृपा कर:
> (a) वादी के अपने शब्दों में माँगा गया अनुतोष प्रदान किया जाए: "मुझे मेरे पैसे ब्याज के साथ वापस चाहिए।";
> (b) प्रतिवादी से वादी को इस कार्यवाही का व्यय दिलाया जाए;
> (c) न्यायहित में जो अन्य आदेश यह माननीय न्यायालय उचित समझे, पारित किया जाए।
>
> इस कृपा के लिए वादी सदैव आभारी रहेगा।

</details>

![The offline Hindi draft in the app](proof/screenshots/draft-hindi.png)

The PDFs: [internet](proof/samples/cloud-hindi-to-hindi.pdf), [offline](proof/samples/offline-hindi-to-hindi.pdf),
[template](proof/samples/template-hindi-to-hindi.pdf). The facts page of the offline one:

<img src="proof/screenshots/pdf-hindi.png" alt="Facts page of the Hindi PDF" width="520">

## Legal advice

> Mera landlord 60,000 ka security deposit wapas nahi kar raha, ghar khaali kiye do mahine ho gaye. Kya karun?

<details><summary>Written by Groq, gpt-oss-120b, 1.8 s</summary>

> Aapko sabse pehle landlord ko likhit demand bhejna chahiye, jisme aap deposit ki rakam (₹60,000) aur uski wapas karne ki deadline clearly likhen. Is demand ke saath aapke rent agreement, deposit receipt aur koi bhi payment proof attach kar dein, taaki aapke paas saboot ho. Agar landlord is demand ka jawab nahi deta ya deposit wapas nahi karta, to aapko ek legal notice bhejna hoga – yeh notice aap khud bhi bhej sakte hain ya ek advocate ke through, aur isme aapko notice ki date se 15 din ke andar payment karne ka samay dena hoga.
>
> Agar phir bhi landlord deposit wapas nahi karta, to aap rent authority ya civil court mein recovery suit file kar sakte hain. Court ya rent authority ko aapke sabhi documents (rent agreement, deposit receipt, demand letter, legal notice) ki zaroorat padegi, aur aapko apna case present karna hoga ki landlord ne bina kisi valid reason ke deposit wapas nahi kiya. Court aapko deposit wapas karne ka order de sakti hai, saath hi interest aur legal costs bhi.
>
> Agar landlord ne aapko zabardasti ghar se bahar nikaal diya hai, to turant police (112) ko inform karein aur 6 mahine ke andar possession wapas pane ke liye case file karein. Is case ke liye bhi aapko likhit notice, rent agreement aur deposit ka saboot dikhana hoga. Agar aapko aage ki legal steps ya notice drafting mein madad chahiye, to ek lawyer se salah mashwara karna behtar rahega.

</details>

<details open><summary>Written by Gemma 4 E2B on this computer, 17.0 s</summary>

> Agar aapka landlord 60,000 ka security deposit wapas nahi kar raha hai aur ghar khaali karne do do mahine ho gaye hain, toh aapko pehle likhit notice bhejna chahiye. Is notice mein saaf batayein ki aap deposit wapas chahte hain aur ek samay seema dein.
>
> Agar landlord phir bhi deposit wapas nahi karta hai, toh aapko legal notice bhejna chahiye. Agar ghar khali karne ke liye kaha ja raha hai, toh likhit notice maangein. Agar aapko zabardasti bahar kar diya gaya hai, toh aap police ko call kar sakte hain aur 6 mahine ke andar possession wapas pane ke liye case file kar sakte hain.
>
> Kiraya na dene ki situation mein, aap landlord ko notice bhejkar state ke kanoon ke tahat eviction case file kar sakte hain. Deposit wapas na milne ki baat ke liye, account details aur deadline ke saath likhit demand bhejein, aur phir legal notice, aur aakhir mein recovery suit karna pad sakta hai. Aapko sahi kanoon ke liye kisi lawyer se salah leni chahiye.

</details>

<details><summary>Written by the checked law notes, 0.1 s</summary>

> Makaan malik apni marzi se kirayedar ko nikal nahi sakta, bijli-paani nahi kaat sakta aur taala nahi badal sakta: iske liye notice aur court ya rent authority ka order chahiye. Deposit jayaz katauti ke baad wapas karna hota hai.

</details>

![Legal advice in the app](proof/screenshots/advice.png)

## Admin panel

The panel after these runs: three answers from each engine, the limits of the internet AI and the limits per person.

![Admin panel](proof/screenshots/admin.png)

## 56 test cases

`scripts/run_eval.py` sends 56 invented requests through the same code as the app, then checks each draft: is the case type
right, is each named party on the right side, are the listed facts there, and does it avoid the words listed as wrong for
that case.

| Check | Template only | Offline model |
|---|---|---|
| Drafts finished | 56 of 56 | 56 of 56 |
| Right case type | 47 of 50 | 47 of 50 |
| Named parties on the right side | 57 of 60, 3 left open to confirm, 0 wrong | 57 of 60, 3 left open to confirm, 0 wrong |
| Drafts without anything they must not say | 56 of 56 | 56 of 56 |
| Facts and terms that must be there | 390 of 393 (99 %) | 370 of 393 (94 %) |
| Average time per draft | 0.1 s | 12.5 s |

The template scores high on facts because it quotes the client word for word. The model writes real legal sentences, and a fact
in other words ("three-year-old" for "3-year-old") counts as missing here. Every case and every miss is listed in the reports:
[template](proof/evaluation-template.md), [offline model](proof/evaluation-local.md). The internet AI was not run on the 56
cases.

These numbers cannot tell whether a sentence makes sense, so all offline drafts were also read one by one, though not by a
lawyer. That turned up mistakes the numbers had missed, such as landlord and tenant swapped when nobody was named. The app
now checks for those and the run was repeated. What is still wrong in the drafts of the final run:

| Case | Mistake in the offline draft |
|---|---|
| `vague_01` | the victim issues the cheque, although Ramesh did |
| `custody_02` | the mother asks for supervised visits for herself instead of for the father |
| `bail_01`, `bail_02` | the Complainant asks for bail for the Accused; `bail_02` also leaves out that the business partner filed the FIR |
| `fir_01` | the Complainant asks to quash her own FIR, although the husband wants that |
| `criminal_02` | the Accused is to recover the stolen money from others |
| `hinglish_01` | the prayer says "File a complaint", which is no relief |
| `vague_04` | the prayer asks for a refund, the client wants compensation |
| `no_names_02` | maintenance only for the child, the client did not limit it |
| `commercial_01` | asks for Rs 50 crore as damages; that is the price of the goods, the client named no sum |
| `consumer_02` | calls Rs 15 lakh the amount in dispute, but that is only the builder's extra demand (the template does this too) |
| `tenant_03` | muddled: the locked-out tenant asks for "vacant possession" and for damages until "actual vacation" |
| `termination_02` | leaves out that the employee was pregnant |
| `vague_03` | leaves out that the bank does not return the money |

That is 14 of the 50 ordinary drafts. The model words a draft a little differently each time, so another run has other mistakes.
This is why every draft has to be read before it is used.

## Offline models compared

On 60 other prompts, the app would have used 57 answers of Gemma 4 E2B (the default), 49 of our own fine-tuned Qwen3-1.7B and
8 of the same Qwen model before training. So the training worked, but Gemma is still better, and it is the default for that
reason. All 180 answers are in [model-comparison.md](proof/model-comparison.md), with the two reasons why the numbers are not
a fair race.

## Automatic tests

All 330 tests of the backend pass. The output is in [tests.txt](proof/tests.txt). The tests use no internet and no AI model: they
replace the AI with fixed answers, good and bad ones, and check what the app does with them.

## Run it yourself

From the project folder, after the setup in the [README](../README.md):

```bash
cd backend
python -m pytest                                    # the tests
python ../scripts/run_eval.py                       # 56 cases, template only, a few seconds
python ../scripts/run_eval.py --engine local        # 56 cases, offline model, about 10 minutes
```

To see the fallback, start the app, switch the internet off and ask for a draft. The note above the draft says who wrote it.

## What this does not prove

- **That a draft is ready for court.** No lawyer has checked these drafts. They need one before use.
- **A fair score on new cases.** Some rules were corrected while looking at the 56 cases, so the results there are better than
  they would be on cases nobody has seen.
- **Every kind of document.** Bail and quashing applications get the form of a complaint, which makes the wrong person ask for
  the bail. Consumer disputes get the form of a civil suit. Such drafts have to be rewritten by hand.
- **Refusing forged evidence.** Legal advice refuses to help with it. Drafting does not: 6 of the 56 requests ask for it, and
  each one gets a draft.
- **The Docker setup.** The runs above used Python and PostgreSQL directly. The Docker images were not built for this page.
- **Many users at once.** All runs had one user on one computer. The times depend on the computer.
