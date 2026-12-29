# Offline models compared on 60 prompts

The people and disputes are invented, and none of these kinds of dispute was used to train our model. An answer passes when the app would use it:
right language, every amount and date kept, nothing the client did not say, no request forgotten.

| Model | Passed |
|---|---|
| Gemma 4 E2B (default) | 57 of 60 |
| Our fine-tuned Qwen3-1.7B | 49 of 60 |
| Qwen3-1.7B before training | 8 of 60 |

Two things to know when reading the numbers:

- Gemma answered with the app's own long instructions and, as in the app, got one more try when its first answer failed. The other two answered the short prompt our model was trained with, once.
- The check looks for wrong or missing facts, not for good style. In Hindi, many answers of our model pass and still read badly, so the app only asks it for English. Some of the rules in the check were written after reading these answers, which makes the numbers slightly too good.

| Text | Gemma 4 E2B (default) | Our fine-tuned Qwen3-1.7B | Qwen3-1.7B before training |
|---|---|---|---|
| Facts, English to English | 5 of 5 | 5 of 5 | 1 of 5 |
| Facts, English to Hindi | 5 of 5 | 3 of 5 | 3 of 5 |
| Reliefs, English to English | 5 of 5 | 5 of 5 | 0 of 5 |
| Reliefs, English to Hindi | 5 of 5 | 3 of 5 | 1 of 5 |
| Facts, Hinglish to English | 4 of 5 | 4 of 5 | 1 of 5 |
| Facts, Hinglish to Hindi | 5 of 5 | 5 of 5 | 1 of 5 |
| Reliefs, Hinglish to English | 5 of 5 | 4 of 5 | 0 of 5 |
| Reliefs, Hinglish to Hindi | 4 of 5 | 3 of 5 | 0 of 5 |
| Facts, Hindi to English | 5 of 5 | 5 of 5 | 1 of 5 |
| Facts, Hindi to Hindi | 5 of 5 | 4 of 5 | 0 of 5 |
| Reliefs, Hindi to English | 5 of 5 | 4 of 5 | 0 of 5 |
| Reliefs, Hindi to Hindi | 4 of 5 | 4 of 5 | 0 of 5 |

## All answers

### 1. facts, English to English

```text
Client: Lakshmi Reddy
Other side: Arjun Mehta
Facts: Arjun Mehta posted lies about my shop on Facebook on 16 April 2025. My customers stopped coming.
```

**Gemma 4 E2B (default)**: passed

```text
That Arjun Mehta posted lies about the Plaintiff's shop on Facebook on 16 April 2025.
That as a result of the posts made by Arjun Mehta, the Plaintiff's customers stopped coming to the shop.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Defendant posted false information about the Plaintiff's shop on Facebook on 16 April 2025.
That the Defendant's actions caused the Plaintiff's customers to stop coming.
```

### 2. facts, English to Hindi

```text
Client: Anita Verma
Other side: not given
Facts: My former partner posted lies about my shop on Facebook on 16 January 2021. He refuses to delete the post.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि वादी का पूर्व साथी ने दिनांक १६ जनवरी २०२१ को फेसबुक पर वादी की दुकान के बारे में झूठी बातें पोस्ट कीं।
यह कि प्रतिवादी ने उक्त पोस्ट को हटाने से इनकार कर दिया।
```

**Our fine-tuned Qwen3-1.7B**: not used, it leaves out the date 16/1/2021

```text
यह कि प्रतिवादी ने वादी के परिसर पर फेसबुक पर झूठ लिखा।
यह कि प्रतिवादी ने उक्त वीडियो बनाने से इनकार कर दिया।
```

### 3. reliefs, English to English

```text
Reliefs asked for: remove the post and pay 5,00,000 rupees
Facts: sunita devi posted lies about my shop on facebook in june 2023 my customers stopped coming he refuses to delete the post
```

**Gemma 4 E2B (default)**: passed

```text
Remove the post made by the Defendant on Facebook.
Pay the Plaintiff the sum of five lakh rupees.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
restrain the Defendant from posting any further defamatory or false information about the Plaintiff on Facebook
direct the Defendant to remove the post and pay the Plaintiff compensation of Rs. 5,00,000
```

### 4. reliefs, English to Hindi

```text
Reliefs asked for: remove the post and pay ₹75,000
Facts: Suresh Sharma posted lies about my shop on Facebook on 8 June 2024. My customers stopped coming. He refuses to delete the post.
```

**Gemma 4 E2B (default)**: passed

```text
प्रतिवादी को फेसबुक पर किए गए पोस्ट को हटाने का आदेश दिया जाए।
प्रतिवादी को वादी को ₹75,000 का भुगतान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: not used, it leaves out that the client asked to have something removed; it makes the court give something to प्रतिवादी, while वादी is the one who asks (write "प्रतिवादी को ... लौटाने का आदेश दिया जाए" or "वादी को ... दिलाया जाए")

```text
प्रतिवादी को जिला निर्वाहक के पद से घटा दिया जाए
प्रतिवादी को वादी को 75,000 रुपये मुआवजा दिलाया जाए
```

### 5. facts, Hinglish to English

```text
Client: not given
Other side: Suresh Sharma
Facts: Suresh Sharma ne May 2021 mein Facebook par meri dukaan ke baare mein jhooth likha. Mera 800000 rupaye ka nuksaan hua.
```

**Gemma 4 E2B (default)**: passed

```text
That Suresh Sharma wrote false statements about the Plaintiff's shop on Facebook in May 2021.
That as a result of the said false statements, the Plaintiff suffered a loss of Rs. 800000/-.
```

**Our fine-tuned Qwen3-1.7B**: not used, it adds a cheque, which the client never mentioned

```text
That the Defendant wrote false things on May 2021 on the Plaintiff's shop.
That the Plaintiff's cheque was dishonoured amounting to Rs. 8,00,000.
```

### 6. facts, Hinglish to Hindi

```text
Client: Lakshmi Reddy
Other side: Sunita Devi
Facts: Sunita Devi ne 13 April 2025 ko Facebook par meri dukaan ke baare mein jhooth likha. Wo post hatane se mana kar raha hai.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि प्रतिवादी सुनीता देवी ने दिनांक १३ अप्रैल २०२५ को फेसबुक पर वादी की दुकान के बारे में झूठ लिखा।
यह कि प्रतिवादी सुनीता देवी उक्त पोस्ट को हटाने से मना कर रही हैं।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि प्रतिवादी ने 13 अप्रैल 2025 को वादी के परिसर (दुकान) के बारे में जोहों से जहाँ लिखा।
यह कि प्रतिवादी उपरोक्त टिप्पणी लिखने से मना कर रहा है।
```

### 7. reliefs, Hinglish to English

```text
Reliefs asked for: post hatwao aur Rs 2,00,000 dilwao
Facts: Deepak Mishra ne 19 April 2021 ko Facebook par meri dukaan ke baare mein jhooth likha. Mere customer aana band ho gaye. Mera 2 lakh ka nuksaan hua. Wo post hatane se mana kar raha hai.
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Defendant to remove the defamatory post.
Direct the Defendant to pay the Plaintiff Rs 2,00,000/-.
```

**Our fine-tuned Qwen3-1.7B**: not used, it leaves out that the client asked to have something removed

```text
award compensation to the Plaintiff of Rs. 2,00,000
direct the Defendant to pay compensation to the Plaintiff
```

### 8. reliefs, Hinglish to Hindi

```text
Reliefs asked for: post hatwao aur 2 lakh dilwao
Facts: Mera purana partner ne April 2024 mein Facebook par meri dukaan ke baare mein jhooth likha. Mera 2 lakh ka nuksaan hua.
```

**Gemma 4 E2B (default)**: passed

```text
प्रतिवादी को उक्त पोस्ट को तत्काल हटाने का आदेश दिया जाए।
प्रतिवादी को वादी को दो लाख रुपये का भुगतान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: not used, it leaves out that the client asked to have something removed; it makes the court give something to प्रतिवादी, while वादी is the one who asks (write "प्रतिवादी को ... लौटाने का आदेश दिया जाए" or "वादी को ... दिलाया जाए")

```text
प्रतिवादी को वादी की सुनवाई का विधि द्वारा दिलाया जाए
प्रतिवादी को वादी को 2,00,000 रुपये मुआवजा दिलाया जाए
```

### 9. facts, Hindi to English

```text
Client: Suresh Sharma
Other side: not given
Facts: मेरा पुराना पार्टनर ने 20 फरवरी 2023 को फेसबुक पर मेरी दुकान के बारे में झूठ लिखा। मेरे ग्राहक आना बंद हो गए। मेरा 1.5 लाख रुपये का नुकसान हुआ। वह पोस्ट हटाने से मना कर रहा है।
```

**Gemma 4 E2B (default)**: passed

```text
That the Plaintiff's old partner wrote a false post on Facebook regarding the Plaintiff's shop on 20 February 2023.
That as a result of the said post, the Plaintiff's customers stopped coming.
That the Plaintiff suffered a loss of Rs. 1.5 lakh.
That the said old partner is refusing to remove the post.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Defendant falsely wrote about the Plaintiff's shop on Facebook on 20 February 2023.
That the Plaintiff's customers have stopped coming.
That the Plaintiff suffered a loss of Rs. 1,50,000.
That the Defendant refuses to delete the post.
```

### 10. facts, Hindi to Hindi

```text
Client: लक्ष्मी रेड्डी
Other side: अर्जुन मेहता
Facts: अर्जुन मेहता ने 07/05/2021 को फेसबुक पर मेरी दुकान के बारे में झूठ लिखा। वह पोस्ट हटाने से मना कर रहा है।
```

**Gemma 4 E2B (default)**: passed

```text
यह कि वादी लक्ष्मी रेड्डी की दुकान के बारे में प्रतिवादी अर्जुन मेहता ने दिनांक 07/05/2021 को फेसबुक पर झूठ लिखा।
यह कि प्रतिवादी अर्जुन मेहता उक्त पोस्ट को हटाने से मना कर रहा है।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि प्रतिवादी ने 7 मई 2021 को वादी की दुकान के बारे में फेसबुक पर निकले झूठों का उपयोग किया।
यह कि प्रतिवादी ने उप्साह का उत्तर दिया है।
```

### 11. reliefs, Hindi to English

```text
Reliefs asked for: पोस्ट हटवाएँ और 1,50,000 रुपये दिलवाएँ
Facts: इमरान खान ने पिछले साल फेसबुक पर मेरी दुकान के बारे में झूठ लिखा। मेरे ग्राहक आना बंद हो गए। मेरा ₹1,50,000 का नुकसान हुआ। वह पोस्ट हटाने से मना कर रहा है।
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Defendant to remove the post.
Direct the Defendant to pay the Plaintiff ₹1,50,000/-.
```

**Our fine-tuned Qwen3-1.7B**: not used, it asks the court for the opposite of what the client wants

```text
restrain the Defendant from deleting the post
direct the Defendant to pay the Plaintiff damages of Rs. 1,50,000
```

### 12. reliefs, Hindi to Hindi

```text
Reliefs asked for: पोस्ट हटवाएँ और 8,00,000 रुपये दिलवाएँ
Facts: मेरा पुराना पार्टनर ने 17 सितंबर 2025 को फेसबुक पर मेरी दुकान के बारे में झूठ लिखा। मेरे ग्राहक आना बंद हो गए। वह पोस्ट हटाने से मना कर रहा है।
```

**Gemma 4 E2B (default)**: passed

```text
प्रतिवादी को फेसबुक पर उक्त पोस्ट को तत्काल हटाने का आदेश दिया जाए।
प्रतिवादी को वादी को रुपये 8,00,000/- (आठ लाख रुपये मात्र) का भुगतान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: not used, it leaves out that the client asked to have something removed; it makes the court give something to प्रतिवादी, while वादी is the one who asks (write "प्रतिवादी को ... लौटाने का आदेश दिया जाए" or "वादी को ... दिलाया जाए")

```text
प्रतिवादी को वादी की टीम को रिक्त करने का निर्देश दिया जाए
प्रतिवादी को वादी को 8,00,000 रुपये दिलाया जाए
```

### 13. facts, English to English

```text
Client: not given
Other side: Pooja Nair
Facts: Our father died in October 2024 and Pooja Nair is not giving me my share in the house in Jaipur. He is trying to sell the house.
```

**Gemma 4 E2B (default)**: passed

```text
That the Plaintiff's father died in October 2024.
That the Defendant, Pooja Nair, is not giving the Plaintiff his share in the house in Jaipur.
That the Defendant is trying to sell the house.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Plaintiff's father died in October 2024.
That the Defendant is not handing over the share of the house to the Plaintiff at Jaipur.
That the Defendant is trying to sell the house.
```

### 14. facts, English to Hindi

```text
Client: Harpreet Singh
Other side: Joseph Thomas
Facts: Our father died in January 2023 and Joseph Thomas is not giving me my share in the house in Saket, Delhi. There is no will. We are three siblings.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि वादी के पिता का देहांत जनवरी २०२३ में हो गया था।
यह कि वादी और प्रतिवादी तीनों भाई हैं।
यह कि वादी के पिता की संपत्ति साकेत, दिल्ली में है।
यह कि वादी के पिता की कोई वसीयत नहीं है।
यह कि प्रतिवादी वादी को घर में उनका हिस्सा नहीं दे रहा है।
```

**Our fine-tuned Qwen3-1.7B**: not used, it adds a marriage, which the client never mentioned; it adds children, which the client never mentioned; it leaves out the date 1/2023

```text
यह कि वादी का विवाह प्रतिवादी से सिकागर छोड़ दिया गया था।
यह कि प्रतिवादी वादी को सकेत में अपना भाग नहीं देता।
यह कि विवाह का विवरण नहीं है।
यह कि वादी एवं उसके विवाहित भाई एवं विवादी तीनों ही संतान हैं।
```

### 15. reliefs, English to English

```text
Reliefs asked for: my share in the house
Facts: our father died on 22 may 2023 and my brother is not giving me my share in the house in surat. there is no will. he is trying to sell the house. we are three siblings.
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Defendant to hand over the Plaintiff's share in the house.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
distribute the property in favour of the Plaintiff
```

### 16. reliefs, English to Hindi

```text
Reliefs asked for: my share in the house
Facts: Our father died last year and Farah Sheikh is not giving me my share in the house in Nagpur. There is no will. He is trying to sell the house. We are three siblings.
```

**Gemma 4 E2B (default)**: passed

```text
प्रतिवादी को वादी को घर का हिस्सा लौटाने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रतिवादी को वादी का परिसर नागपुर में भविष्य जमा करने का निर्देश दिया जाए
```

### 17. facts, Hinglish to English

```text
Client: Sunita Devi
Other side: Mahesh Gupta
Facts: hamare pitaji ka pichle saal dehant ho gaya aur mahesh gupta muje noida wale ghar mein mera hissa nhi de raha wo ghar bechne ki koshish kar rha hai
```

**Gemma 4 E2B (default)**: passed

```text
That the Plaintiff's father passed away in the last year.
That the Defendant is not giving the Plaintiff's share in the Noida house.
That the Defendant is trying to sell the house.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Defendant left the house to the Plaintiff's father last year.
That the Defendant does not let the Plaintiff into the house at Noida.
That the Defendant is trying to evict the Plaintiff from the house.
```

### 18. facts, Hinglish to Hindi

```text
Client: Imran Khan
Other side: Deepak Mishra
Facts: hamare pitaji ka 5 october 2026 ko dehant ho gaya aur deepak mishra mujhe bhopal wale ghar mein mera hissa nahi de raha wo ghar bechne ki koshish kar raha hai
```

**Gemma 4 E2B (default)**: passed

```text
यह कि वादी के पिताजी का देहांत 5 अक्टूबर 2026 को हो गया।
यह कि प्रतिवादी वादी को भोपाल वाले घर में उनका हिस्सा नहीं दे रहा है।
यह कि प्रतिवादी उस घर को बेचने की कोशिश कर रहा है।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि प्रतिवादी ने 5 अक्टूबर 2026 को वादी के पिता को देहान्तिक रूप से हो दिया।
यह कि प्रतिवादी वादी की सुनवाई के लिए भोपाल स्थित वादी की संपत्ति में नहीं देता।
यह कि प्रतिवादी वादी के परिवार को घर का भाग देने का वादा कर रहा है।
यह कि प्रतिवादी घर के भाग को बनाने में कोशिश कर रहा है।
```

### 19. reliefs, Hinglish to English

```text
Reliefs asked for: ghar mein mera hissa
Facts: Hamare pitaji ka January 2022 mein dehant ho gaya aur mera bhai muje Kanpur wale ghar mein mera hissa nhi de raha. Koi vasiyat nahi hai. Wo ghar bechne ki koshish kar rha hai.
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Defendant to hand over the Plaintiff's share in the property.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Defendant to hand over a part of the house to the Plaintiff
```

### 20. reliefs, Hinglish to Hindi

```text
Reliefs asked for: ghar mein mera hissa
Facts: hamare pitaji ka september 2022 mein dehant ho gaya aur mera bhai mujhe nagpur wale ghar mein mera hissa nahi de raha. koi vasiyat nahi hai. wo ghar bechne ki koshish kar raha hai. hum teen bhai behen hain.
```

**Gemma 4 E2B (default)**: passed

```text
वादी को उक्त घर का हिस्सा दिलाया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रतिवादी को वादी की संपत्ति (जमीन) पर रहने का निर्देश दिया जाए
```

### 21. facts, Hindi to English

```text
Client: Mahesh Gupta
Other side: Vijay Patil
Facts: हमारे पिताजी का 23 अगस्त 2022 को देहांत हो गया और विजय पाटिल मुझे इंदौर वाले घर में मेरा हिस्सा नहीं दे रहा। कोई वसीयत नहीं है। वह घर बेचने की कोशिश कर रहा है। हम तीन भाई-बहन हैं।
```

**Gemma 4 E2B (default)**: passed

```text
That the Plaintiff's father passed away on 23 August 2022.
That the Defendant is not giving the Plaintiff's share in the house in Indore.
That there is no will.
That the Defendant is trying to sell the house.
That the Plaintiff and the Defendant are three siblings.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Plaintiff's father died on 23 August 2022.
That the Defendant has not allotted any share to the Plaintiff at Indore.
That there is no will.
That the Defendant is trying to sell the house.
That the Plaintiff and the Defendant have three brothers and sisters.
```

### 22. facts, Hindi to Hindi

```text
Client: not given
Other side: not given
Facts: हमारे पिताजी का 22/04/2024 को देहांत हो गया और मेरा भाई मुझे लखनऊ वाले घर में मेरा हिस्सा नहीं दे रहा। कोई वसीयत नहीं है। वह घर बेचने की कोशिश कर रहा है। हम तीन भाई-बहन हैं।
```

**Gemma 4 E2B (default)**: passed

```text
यह कि वादी के पिताजी का देहांत दिनांक 22/04/2024 को हो गया।
यह कि वादी का भाई वादी को लखनऊ वाले घर में उसका हिस्सा नहीं दे रहा है।
यह कि वादी के पिताजी की कोई वसीयत नहीं है।
यह कि वादी और उसके भाई-बहनों में तीन भाई-बहन हैं।
यह कि प्रतिवादी घर बेचने की कोशिश कर रहा है।
```

**Our fine-tuned Qwen3-1.7B**: not used, it adds a marriage, which the client never mentioned

```text
यह कि वादी का 22 अप्रैल 2024 को अपना विवाह समाप्त हो गया।
यह कि प्रतिवादी ने वादी के विधि वादी का घर में भाग नहीं दिया है।
यह कि प्रतिवादी का विवाह समाप्त हो गया।
यह कि प्रतिवादी घर बेचने की कोशिश कर रहा है।
यह कि वादी एवं प्रतिवादी के तीन भाई-बहन हैं।
```

### 23. reliefs, Hindi to English

```text
Reliefs asked for: घर में मेरा हिस्सा
Facts: हमारे पिताजी का मार्च 2026 में देहांत हो गया और सुरेश शर्मा मुझे पुणे वाले घर में मेरा हिस्सा नहीं दे रहा। वह घर बेचने की कोशिश कर रहा है। हम तीन भाई-बहन हैं।
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Defendant to hand over the Plaintiff's share in the house.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
distribute the property to the Plaintiff
```

### 24. reliefs, Hindi to Hindi

```text
Reliefs asked for: घर में मेरा हिस्सा
Facts: हमारे पिताजी का 2 मई 2021 को देहांत हो गया और सुरेश शर्मा मुझे साकेत, दिल्ली वाले घर में मेरा हिस्सा नहीं दे रहा। कोई वसीयत नहीं है। वह घर बेचने की कोशिश कर रहा है। हम तीन भाई-बहन हैं।
```

**Gemma 4 E2B (default)**: passed

```text
प्रतिवादी को वादी को घर में उसका हिस्सा देने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रतिवादी को वादी को सुरेश शर्मा के द्वारा खरीदी गई सुरक्षा का रिक्त संपत्ति दिलाने का निर्देश दिया जाए
```

### 25. facts, English to English

```text
Client: Pooja Nair
Other side: not given
Facts: my driver stole 3,50,000 rupees and my gold chain from my house in lucknow two weeks ago it is seen in the cctv he had been working with us for four years he has switched off his phone
```

**Gemma 4 E2B (default)**: passed

```text
That the Complainant's driver stole rupees 3,50,000/- from the Complainant's house in Lucknow.
That the Complainant's driver also stole the gold chain from the Complainant's house in Lucknow.
That the theft was seen in the CCTV.
That the driver had been working with the Complainant for four years.
That the driver has switched off his phone.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Accused stole Rs. 3,50,000 from the Complainant and the gold chain from the Complainant's house at Lucknow two weeks ago.
That the Complainant saw the stolen goods on CCTV.
That the Accused had been working with the Complainant for four years.
That the Accused has turned off the phone.
```

### 26. facts, English to Hindi

```text
Client: Sunita Devi
Other side: not given
Facts: My driver stole ₹1,50,000 and my gold chain from my house in Indore on 2 October 2025. It is seen in the CCTV. He had been working with us for two years. He has switched off his phone.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि अभियुक्त ने दिनांक 2 अक्टूबर 2025 को इंदौर में परिवादी के घर से ₹1,50,000 और परिवादी की सोने की चेन चोरी कर ली।
यह कि यह घटना सीसीटीवी में देखी गई है।
यह कि अभियुक्त परिवादी के साथ दो वर्ष तक काम कर रहा था।
यह कि अभियुक्त ने अपना फोन बंद कर दिया है।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि अभियुक्त ने 2 अक्टूबर 2025 को परिवादी के मकान से 1,50,000 रुपये मूल्य का वस्तु (दिवार का छेल) एवं परिवादी का चारों सिरों का जलाने का रिस्क लिया।
यह कि परिवादी के वैद्यता वीडियो में देखा जाता है।
यह कि अभियुक्त के दो साल से परिवादी के परिसर में कार्यरत है।
यह कि अभियुक्त ने अपने फोन को बंद कर दिया है।
```

### 27. reliefs, English to English

```text
Reliefs asked for: get my things back and punish him
Facts: Deepak Mishra stole Rs. 5,00,000 and my gold chain from my house in Bhopal on 9 May 2021. He has switched off his phone.
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Accused to return the complainant's property.
Punish the Accused for the theft.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Accused to hand over the gold chain to the Complainant
punish the Accused in accordance with law
```

### 28. reliefs, English to Hindi

```text
Reliefs asked for: get my things back and punish him
Facts: Sunita Devi stole 3,50,000 rupees and my gold chain from my house in Lucknow on 13/07/2023. It is seen in the CCTV. He had been working with us for ten days.
```

**Gemma 4 E2B (default)**: passed

```text
परिवादी को उसके सामान, जिसमें तीन लाख पचास हजार रुपये और सोने की चेन शामिल है, को तत्काल लौटाने का आदेश दिया जाए।
अभियुक्त को उसके कृत्य के लिए दंडित किया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
अभियुक्त को परिवादी की संपदा लौटाने का निर्देश दिया जाए
अभियुक्त को विधि अनुसार दंडित किया जाए
```

### 29. facts, Hinglish to English

```text
Client: Sunita Devi
Other side: Joseph Thomas
Facts: Joseph Thomas ne 02/03/2026 ko Surat wale ghar se 200000 rupaye aur sone ki chain chura li. CCTV mein dikh rha hai.
```

**Gemma 4 E2B (default)**: not used, it does not call the client Complainant and the other side Accused (put Accused before the name of the other side)

```text
That Joseph Thomas on 02/03/2026 stole Rs. 200000/- and a gold chain from the house in Surat.
That the CCTV shows Joseph Thomas committing the said act.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Accused took Rs. 2,00,000 and a chain of gold from the Complainant's house at Surat on 2 March 2026.
That the CCTV footage shows the above.
```

### 30. facts, Hinglish to Hindi

```text
Client: Harpreet Singh
Other side: Kavita Joshi
Facts: Kavita Joshi ne 14/09/2023 ko Surat wale ghar se Rs 3,50,000 aur sone ki chain chura li. CCTV mein dikh raha hai. Wo 4 saal se hamare yahan kaam kar raha tha.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि अभियुक्त कविता जोशी ने दिनांक 14/09/2023 को सूरत वाले घर से रुपये 3,50,000 और सोने की चेन चुरा ली।
यह कि अभियुक्त कविता जोशी चार साल से परिवादी के यहां काम कर रही थी।
यह कि उक्त घटना सीसीटीवी में दिखाई दे रही है।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि अभियुक्त ने 14 सितंबर 2023 को सूरत स्थित परिवादी के परिसर से 3,50,000 रुपये और सोने की छात्रा की चौरासी छोड़ दी।
यह कि परिवादी के पास एक वीडियो कॉर्ड उपलब्ध है, जो अभियुक्त के व्यवहार को दर्ज करता है।
यह कि अभियुक्त 4 साल से परिवादी के परिसर पर कार्यरत है।
```

### 31. reliefs, Hinglish to English

```text
Reliefs asked for: mera saamaan vapas mile aur usko saza ho
Facts: sunita devi ne february 2025 mein jaipur wale ghar se rs 1,50,000 aur sone ki chain chura li usne phone band kar diya hai
```

**Gemma 4 E2B (default)**: passed

```text
Direct the return of the Complainant's property.
Direct the Accused to be punished.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Accused to return Rs. 1,50,000 to the Complainant
punish the Accused in accordance with law
```

### 32. reliefs, Hinglish to Hindi

```text
Reliefs asked for: mera saamaan wapas mile aur usko saza ho
Facts: joseph thomas ne 2 hafte pehle lucknow wale ghar se 5 lakh aur sone ki chain chura li usne phone band kar diya hai
```

**Gemma 4 E2B (default)**: not used, it makes the court give something to अभियुक्त, while परिवादी is the one who asks (write "अभियुक्त को ... लौटाने का आदेश दिया जाए" or "परिवादी को ... दिलाया जाए")

```text
अभियुक्त को परिवादी का सामान वापस लौटाया जाए।
अभियुक्त को सज़ा दी जाए।
```

**Our fine-tuned Qwen3-1.7B**: not used, it leaves out that the client asked to punish the other side

```text
अभियुक्त को परिवादी की सुविधा (सामान) लौटाने का निर्देश दिया जाए
अभियुक्त को विधि अनुसार विधि द्वारा गिरफ्तार कर उसका कार्यवाही किया जाए
```

### 33. facts, Hindi to English

```text
Client: Anita Verma
Other side: Suresh Sharma
Facts: सुरेश शर्मा ने कल नोएडा वाले घर से 75,000 रुपये और सोने की चेन चुरा ली। वह एक साल से हमारे यहाँ काम कर रहा था।
```

**Gemma 4 E2B (default)**: passed

```text
That Suresh Sharma had stolen Rs. 75,000 and a gold chain from the house in Noida.
That Suresh Sharma had been working with the Complainant for one year.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Accused took Rs. 75,000 and a chain from the Complainant's house at Noida yesterday.
That the Accused has been working with the Complainant at the Complainant's place for one year.
```

### 34. facts, Hindi to Hindi

```text
Client: not given
Other side: पूजा नायर
Facts: पूजा नायर ने दो हफ्ते पहले रांची वाले घर से 1.5 लाख रुपये और सोने की चेन चुरा ली। उसने फोन बंद कर दिया है।
```

**Gemma 4 E2B (default)**: passed

```text
यह कि अभियुक्त पूजा नायर ने दो हफ्ते पहले रांची वाले घर से 1.5 लाख रुपये और सोने की चेन चुरा ली।
यह कि अभियुक्त पूजा नायर ने फोन बंद कर दिया है।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि अभियुक्त ने दो हफ्ते पहले रांची स्थित परिवादी के से 1,50,000 रुपये और सोने की चेन चुरा ली।
यह कि परिवादी ने अभियुक्त से फोन बंद कर दिया है।
```

### 35. reliefs, Hindi to English

```text
Reliefs asked for: मेरा सामान वापस मिले और उसे सजा हो
Facts: इमरान खान ने 05/10/2022 को पुणे वाले घर से 2,00,000 रुपये और सोने की चेन चुरा ली। सीसीटीवी में दिख रहा है। वह एक साल से हमारे यहाँ काम कर रहा था। उसने फोन बंद कर दिया है।
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Accused to return the Complainant's property.
Direct the Accused to be punished.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Accused to return the jewellery to the Complainant
punish the Accused in accordance with law
```

### 36. reliefs, Hindi to Hindi

```text
Reliefs asked for: मेरा सामान वापस मिले और उसे सजा हो
Facts: महेश गुप्ता ने 14 मई 2025 को पुणे वाले घर से 8,00,000 रुपये और सोने की चेन चुरा ली। सीसीटीवी में दिख रहा है। वह एक साल से हमारे यहाँ काम कर रहा था।
```

**Gemma 4 E2B (default)**: not used, it makes the court give something to अभियुक्त, while परिवादी is the one who asks (write "अभियुक्त को ... लौटाने का आदेश दिया जाए" or "परिवादी को ... दिलाया जाए")

```text
अभियुक्त को परिवादी का सामान वापस दिलाया जाए।
अभियुक्त को सजा दी जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
अभियुक्त को परिवादी की सुनवाई के लिए जारी वस्तु लौटाने का निर्देश दिया जाए
अभियुक्त को विधि द्वारा दंडित किया जाए
```

### 37. facts, English to English

```text
Client: not given
Other side: not given
Facts: The school refused admission to my daughter yesterday in Pune. I complained to the education officer on 03/05/2026.
```

**Gemma 4 E2B (default)**: passed

```text
That the school refused admission to the Petitioner's daughter yesterday in Pune.
That the Petitioner complained to the education officer on 03/05/2026.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Respondent refused the Petitioner's daughter admission in a school at Pune yesterday.
That the Petitioner complained to the education officer on 3 May 2026.
```

### 38. facts, English to Hindi

```text
Client: not given
Other side: not given
Facts: the school refused admission to my daughter on 11 february 2023 in saket, delhi. i complained to the education officer on 24 march 2023.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि याचिकाकर्ता की पुत्री का प्रवेश विद्यालय द्वारा दिनांक ११ फरवरी २०२३ को साकेत, दिल्ली में अस्वीकार कर दिया गया।
यह कि याचिकाकर्ता ने दिनांक २४ मार्च २०२३ को शिक्षा अधिकारी को शिकायत की।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि प्रत्यर्थी ने 11 फरवरी 2023 को साकेत, दिल्ली स्थित याचिकाकर्ता की एडमिट शिक्षा देने से अनादरित कर दिया।
यह कि याचिकाकर्ता ने 24 मार्च 2023 को शिक्षा विभाग को शिकायत की।
```

### 39. reliefs, English to English

```text
Reliefs asked for: admission for my daughter
Facts: The school refused admission to my daughter last year in Nagpur. They asked for Rs. 75,000 as donation. I complained to the education officer on 4 May 2021.
```

**Gemma 4 E2B (default)**: passed

```text
Grant admission to the Petitioner's daughter in the school.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Respondent to admit the Petitioner's daughter in the school
```

### 40. reliefs, English to Hindi

```text
Reliefs asked for: admission for my daughter
Facts: the school refused admission to my daughter on 03/07/2024 in bhopal they asked for rs 1,50,000 as donation
```

**Gemma 4 E2B (default)**: passed

```text
याचिकाकर्ता के पुत्री को विद्यालय में प्रवेश प्रदान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रत्यर्थी को याचिकाकर्ता की संस्कृति बताने का निर्देश दिया जाए
```

### 41. facts, Hinglish to English

```text
Client: not given
Other side: not given
Facts: School ne 3 June 2023 ko Patna mein meri beti ko admission dene se mana kar diya. Unhone Rs 8,00,000 donation maanga. Hum EWS category se hain. Maine 6 August 2023 ko shiksha adhikari se shikayat ki.
```

**Gemma 4 E2B (default)**: passed

```text
That the Respondent denied the admission of the Petitioner's daughter in school on 3 June 2023 in Patna.
That the Respondent demanded a donation of Rs 8,00,000.
That the Petitioner belongs to the EWS category.
That the Petitioner filed a complaint with the Education Officer on 6 August 2023.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Respondent refused to admit the Petitioner's daughter in a school on 3 June 2023.
That the Respondent took a donation of Rs. 8,00,000 from the Petitioner.
That both the parties are from the EWS category.
That the Petitioner lodged a complaint with the School Officer on 6 August 2023.
```

### 42. facts, Hinglish to Hindi

```text
Client: Arjun Mehta
Other side: not given
Facts: School ne 12/04/2023 ko Nagpur mein meri beti ko admission dene se mana kar diya. Unhone 3.5 lakh donation maanga. Hum EWS category se hain. Maine 20/06/2023 ko shiksha adhikari se shikayat ki.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि याचिकाकर्ता की बेटी को दिनांक 12/04/2023 को नागपुर में प्रवेश देने से विद्यालय ने मना कर दिया।
यह कि विद्यालय ने प्रवेश के लिए 3.5 लाख रुपये का दान माँगा।
यह कि याचिकाकर्ता और उनका परिवार EWS श्रेणी से संबंधित हैं।
यह कि याचिकाकर्ता ने दिनांक 20/06/2023 को शिक्षा अधिकारी से शिकायत की।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि प्रत्यर्थी ने 12 अप्रैल 2023 को नागपुर स्थित याचिकाकर्ता की छात्रा को एडमिशन देने से मना कर दिया।
यह कि प्रत्यर्थी ने 3,50,000 रुपये दonation किए।
यह कि याचिकाकर्ता एवं प्रत्यर्थी दोनों EWS कैटीगरी में हैं।
यह कि याचिकाकर्ता 20 जून 2023 को शिक्षा अधिकारी से शिकायत की।
```

### 43. reliefs, Hinglish to English

```text
Reliefs asked for: meri beti ka admission
Facts: School ne 17/03/2026 ko Patna mein meri beti ko admission dene se mana kar diya. Hum EWS category se hain. Maine 23/04/2026 ko shiksha adhikari se shikayat ki.
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Respondent to admit the Petitioner's daughter to the school.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Respondent to admit the Petitioner's daughter in the school
```

### 44. reliefs, Hinglish to Hindi

```text
Reliefs asked for: meri beti ka admission
Facts: School ne 18 May 2022 ko Indore mein meri beti ko admission dene se mana kar diya. Unhone 5 lakh donation maanga. Hum EWS category se hain.
```

**Gemma 4 E2B (default)**: passed

```text
याचिकाकर्ता की बेटी का विद्यालय में प्रवेश प्रदान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रत्यर्थी को याचिकाकर्ता की छात्रा बनाने का निर्देश दिया जाए
```

### 45. facts, Hindi to English

```text
Client: Pooja Nair
Other side: not given
Facts: स्कूल ने कल नागपुर में मेरी बेटी को दाखिला देने से मना कर दिया। उन्होंने 5,00,000 रुपये डोनेशन माँगा। मैंने 18/09/2023 को शिक्षा अधिकारी से शिकायत की।
```

**Gemma 4 E2B (default)**: passed

```text
That the school refused to admit the Petitioner's daughter for admission in Nagpur on yesterday.
That the school demanded a donation of Rs. 5,00,000/-.
That the Petitioner complained to the Education Officer on 18/09/2023.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Respondent refused to admit the Petitioner's daughter at a school at Nagpur yesterday.
That the Respondent asked for a donation of Rs. 5,00,000.
That the Petitioner complained to the school principal on 18 September 2023.
```

### 46. facts, Hindi to Hindi

```text
Client: not given
Other side: not given
Facts: स्कूल ने कल सूरत में मेरी बेटी को दाखिला देने से मना कर दिया। हम ईडब्ल्यूएस श्रेणी से हैं। मैंने 12/05/2021 को शिक्षा अधिकारी से शिकायत की।
```

**Gemma 4 E2B (default)**: passed

```text
यह कि याचिकाकर्ता की बेटी को स्कूल ने कल सूरत में दाखिला देने से मना कर दिया।
यह कि याचिकाकर्ता ईडब्ल्यूएस श्रेणी से है।
यह कि याचिकाकर्ता ने 12/05/2021 को शिक्षा अधिकारी से शिकायत की।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि प्रत्यर्थी ने कल सूरत में याचिकाकर्ता की छात्रा को दाखिला देने से मना कर दिया।
यह कि दोनों पक्ष ईडब्ल्यूएस श्रेणी से हैं।
यह कि याचिकाकर्ता ने 12 मई 2021 को प्रत्यर्थी से शिकायत की।
```

### 47. reliefs, Hindi to English

```text
Reliefs asked for: मेरी बेटी का दाखिला
Facts: स्कूल ने 01/02/2021 को नागपुर में मेरी बेटी को दाखिला देने से मना कर दिया। उन्होंने 1,50,000 रुपये डोनेशन माँगा। हम ईडब्ल्यूएस श्रेणी से हैं। मैंने 20/04/2021 को शिक्षा अधिकारी से शिकायत की।
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Respondent to admit the admission of the Petitioner's daughter.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Respondent to admit the Petitioner's daughter in the school
```

### 48. reliefs, Hindi to Hindi

```text
Reliefs asked for: मेरी बेटी का दाखिला
Facts: स्कूल ने 25/06/2021 को पटना में मेरी बेटी को दाखिला देने से मना कर दिया। उन्होंने 8 लाख रुपये डोनेशन माँगा। हम ईडब्ल्यूएस श्रेणी से हैं। मैंने 03/07/2021 को शिक्षा अधिकारी से शिकायत की।
```

**Gemma 4 E2B (default)**: passed

```text
याचिकाकर्ता की बेटी का दाखिला किया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रत्यर्थी को याचिकाकर्ता की छात्रा का दाखिला देने का निर्देश दिया जाए
```

### 49. facts, English to English

```text
Client: Farah Sheikh
Other side: Pooja Nair
Facts: i retired from pooja nair in bhopal on 10/09/2024 after one year of service my gratuity of 1,50,000 rupees is not paid i gave an application on 11/10/2024 they keep saying next month
```

**Gemma 4 E2B (default)**: passed

```text
That the Workman retired from the Management in Bhopal on 10/09/2024 after one year of service.
That the gratuity of Rs. 1,50,000/- was not paid to the Workman.
That the Workman gave an application on 11/10/2024 regarding the payment of the gratuity.
That the Management has stated that the payment will be made next month.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Workman retired from service with the Management at Bhopal on 10 September 2024 after one year of service.
That the Management has not paid the Workman's gratuity of Rs. 1,50,000.
That the Workman gave an application to the Management on 11 October 2024.
That the Management keeps asserting that the payment will be made in the coming month.
```

### 50. facts, English to Hindi

```text
Client: not given
Other side: Farah Sheikh
Facts: I retired from Farah Sheikh in Noida on 14 October 2026 after two months of service. They keep saying next month.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि कर्मकार ने दिनांक १४ अक्टूबर २०२६ को नोएडा में फ़राह शेख से सेवानिवृत्त हो गए।
यह कि कर्मकार ने सेवा की दो महीने की अवधि पूरी की।
यह कि प्रबंधन द्वारा यह कहा गया है कि अगली माह।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि कर्मकार नोएडा स्थित प्रबंधन से 14 अक्टूबर 2026 को एक्सिस दर्ज कर दिया।
यह कि प्रबंधन ने कहा कि कार्यकारी समय बढ़ा रहा है।
```

### 51. reliefs, English to English

```text
Reliefs asked for: my gratuity
Facts: I retired from Arjun Mehta in Nagpur in August 2021 after four years of service. My gratuity of Rs 1.5 lakh is not paid. I gave an application on 07/10/2021.
```

**Gemma 4 E2B (default)**: passed

```text
Direct payment of the gratuity of Rs 1,50,000/- to the Workman.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Management to pay the Workman's gratuity of Rs. 1,50,000
```

### 52. reliefs, English to Hindi

```text
Reliefs asked for: my gratuity
Facts: I retired from the factory in Saket, Delhi on 07/05/2024 after two years of service. They keep saying next month.
```

**Gemma 4 E2B (default)**: passed

```text
प्रबंधन को कर्मकार की देय ग्रेच्युटी राशि का भुगतान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: not used, it makes the court give something to प्रबंधन, while कर्मकार is the one who asks (write "प्रबंधन को ... लौटाने का आदेश दिया जाए" or "कर्मकार को ... दिलाया जाए")

```text
प्रबंधन को कर्मकार की जमकारी दिलाया जाए
```

### 53. facts, Hinglish to English

```text
Client: Sunita Devi
Other side: not given
Facts: Main 2 mahine ki naukri ke baad pichle mahine Surat ki factory se retire hua. Meri 3.5 lakh gratuity nahi mili.
```

**Gemma 4 E2B (default)**: passed

```text
That the Workman was employed for two months.
That the Workman retired from the Surat factory in the last month.
That the Workman did not receive a gratuity of ₹3.5 lakh.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Management terminated the Workman's service after two months.
That the Workman was appointed to a post at Surat last month.
That the Management did not pay the Workman's accrued gratuity of Rs. 3,50,000.
```

### 54. facts, Hinglish to Hindi

```text
Client: Lakshmi Reddy
Other side: not given
Facts: Main 10 din ki naukri ke baad 14 May 2023 ko Indore ki factory se retire hua. Meri 500000 rupaye gratuity nahi mili. Maine 1 June 2023 ko application di thi. Wo har baar agla mahina bolte hain.
```

**Gemma 4 E2B (default)**: passed

```text
यह कि कर्मकार लक्ष्मी रेड्डी ने मुख्य 10 दिन की नौकरी के बाद 14 मई 2023 को इंदौर की फैक्ट्री से सेवानिवृत्ति ली।
यह कि कर्मकार को 500000 रुपये की ग्रेच्युटी नहीं मिली।
यह कि कर्मकार ने 1 जून 2023 को आवेदन दिया था।
यह कि प्रबंधन हर बार अगला महीना बोलते हैं।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि कर्मकार 10 दिन की नौकरी के बाद 14 मई 2023 को इंदौर स्थित प्रबंधन से रिटीरेड हुआ।
यह कि कर्मकार का 5,00,000 रुपये का ग्राट्यूइटी पर निधि नहीं मिली।
यह कि कर्मकारने 1 जून 2023 को आवेदन किया था।
यह कि प्रबंधन यहाँ हर बार अगले महीने को बताता है।
```

### 55. reliefs, Hinglish to English

```text
Reliefs asked for: meri gratuity
Facts: Main 2 saal ki naukri ke baad 22 June 2025 ko Lucknow ki Bright Tech Pvt Ltd se retire hua. Meri 1200000 rupaye gratuity nhi mili. Maine 28 August 2025 ko application di thi. Wo har baar agla mahina bolte hain.
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Management to pay the gratuity amount of INR 12,00,000 to the Workman.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
direct the Management to pay the Workman's gratuity of Rs. 1,2,00,000
```

### 56. reliefs, Hinglish to Hindi

```text
Reliefs asked for: meri gratuity
Facts: main 4 saal ki naukri ke baad pichle mahine surat ki bright tech pvt ltd se retire hua meri 75k gratuity nahi mili maine 25 march 2024 ko application di thi wo har baar agla mahina bolte hain
```

**Gemma 4 E2B (default)**: passed

```text
प्रबंधन को कर्मकार की ७५ हजार रुपये की ग्रेच्युटी का भुगतान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रबंधन को कर्मकार की ग्राट्यूइटी अदा करने का निर्देश दिया जाए
```

### 57. facts, Hindi to English

```text
Client: not given
Other side: not given
Facts: मैं दस दिन की नौकरी के बाद 14 अगस्त 2025 को इंदौर की फैक्ट्री से सेवानिवृत्त हुआ। मैंने 16 अक्टूबर 2025 को आवेदन दिया था। वे हर बार अगला महीना कहते हैं।
```

**Gemma 4 E2B (default)**: passed

```text
That the Workman completed ten days of employment and retired from the factory in Indore on 14 August 2025.
That the Workman submitted an application on 16 October 2025.
That the Management repeatedly stated the next month.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
That the Workman left service with the Management on 14 August 2025 at Indore after a tenure of ten days.
That the Workman applied for a position with the Management on 16 October 2025.
That the Management keeps on stating that the next month.
```

### 58. facts, Hindi to Hindi

```text
Client: कविता जोशी
Other side: ब्राइट टेक प्रा. लि.
Facts: मैं दस दिन की नौकरी के बाद 10/06/2021 को लखनऊ की ब्राइट टेक प्रा. लि. से सेवानिवृत्त हुआ। मेरी 2,00,000 रुपये ग्रेच्युटी नहीं मिली। मैंने 13/07/2021 को आवेदन दिया था। वे हर बार अगला महीना कहते हैं।
```

**Gemma 4 E2B (default)**: passed

```text
यह कि कर्मकार कविता जोशी ने दस दिन की नौकरी के बाद 10/06/2021 को लखनऊ की ब्राइट टेक प्रा. लि. से सेवानिवृत्त हुआ।
यह कि कर्मकार कविता जोशी की 2,00,000 रुपये की ग्रेच्युटी नहीं मिली।
यह कि कर्मकार कविता जोशी ने 13/07/2021 को आवेदन दिया था।
यह कि प्रबंधन हर बार अगला महीना कहता है।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
यह कि कर्मकार 10 दिन की सेवा के बाद 10 जून 2021 को लखनऊ के ब्राइट टेक प्रा. लि. से सेवानिवृत्त हुआ।
यह कि कर्मकार को 2,00,000 रुपये ग्रेच्युटी नहीं मिली।
यह कि कर्मकार ने 13 जुलाई 2021 को आवेदन दिया था।
यह कि प्रबंधन का कहना है कि उनका अगला महीना कहा जाता है।
```

### 59. reliefs, Hindi to English

```text
Reliefs asked for: मेरी ग्रेच्युटी
Facts: मैं चार साल की नौकरी के बाद 20/07/2021 को कानपुर की फैक्ट्री से सेवानिवृत्त हुआ। मेरी 12 लाख रुपये ग्रेच्युटी नहीं मिली। मैंने 08/08/2021 को आवेदन दिया था। वे हर बार अगला महीना कहते हैं।
```

**Gemma 4 E2B (default)**: passed

```text
Direct the Management to pay the amount of twelve lakh rupees as gratuity to the Workman.
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
award compensation to the Workman for mental harassment
```

### 60. reliefs, Hindi to Hindi

```text
Reliefs asked for: मेरी ग्रेच्युटी
Facts: मैं दो साल की नौकरी के बाद दो हफ्ते पहले इंदौर की शर्मा ट्रेडर्स से सेवानिवृत्त हुआ। मेरी 5,00,000 रुपये ग्रेच्युटी नहीं मिली। मैंने 11/08/2025 को आवेदन दिया था। वे हर बार अगला महीना कहते हैं।
```

**Gemma 4 E2B (default)**: passed

```text
प्रबंधन को कर्मकार को पाँच लाख रुपये की ग्रेच्युटी का भुगतान करने का आदेश दिया जाए।
```

**Our fine-tuned Qwen3-1.7B**: passed

```text
प्रबंधन को कर्मकार की ग्रेच्युटी दिलाने का निर्देश दिया जाए
```
