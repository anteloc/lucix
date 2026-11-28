CTO of ‘RansomwareHelp’ Indicted for Wire Fraud – Krebs on Security

Advertisement

[![](/b-flashpoint/1.png)](https://flashpoint.io/ignite/vulnerability-intelligence/?utm_source=krebsonsecurity&utm_medium=display&utm_campaign=brand-vuln&utm_content=vuln-a)

Advertisement

[![](/b-flashpoint/2.png)](https://flashpoint.io/ignite/vulnerability-intelligence/?utm_source=krebsonsecurity&utm_medium=display&utm_campaign=brand-vuln&utm_content=vuln-a)

[![Krebs on Security](https://krebsonsecurity.com/wp-content/uploads/2021/03/kos-27-03-2021.jpg)](https://krebsonsecurity.com/ "Krebs on Security")

[Skip to content](#content "Skip to content")

* [Home](https://krebsonsecurity.com/)
* [About the Author](https://krebsonsecurity.com/about/)
* [Advertising/Speaking](https://krebsonsecurity.com/cpm/)

# CTO of ‘RansomwareHelp’ Indicted for Wire Fraud

November 20, 2026

[15 Comments](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comments)

The chief technology officer and co-founder of **ransomwarehelp.com**, a six year old Florida business that claimed to use “advanced cryptographic tools” to restore data locked by ransomware, has been charged with wire fraud after an FBI sting operation found the company was simply paying the attackers for a decryption key and charging victims a markup for work that was never performed.

![](https://krebsonsecurity.com/wp-content/uploads/2026/11/ransomwarehelp.png)

A portion of the now-defunct website ransomwarehelp.com.

The website RansomwareHelp urged victims “Do not pay the ransom!,” claiming its advanced cryptographic tools could restore 100 percent of data, servers, and systems to their original format, and that there was no need to give in to extortion demands.

“Our cryptography experts use proprietary tools and algorithms to achieve 100% data recovery, all backed by a success rate of over 99%,” the website enthused, claiming the company had over 28 years of experience and a team of 80 experts in cryptography, cybersecurity, forensic analysis and reverse engineering. “We never promote, intermediate or pay ransom to threat actors on behalf of our clients.”

But according to [an indictment](https://krebsonsecurity.com/wp-content/uploads/2026/11/palacio.pdf) (PDF) returned this week in Rhode Island, the company’s co-founder — 52-year-old **Juan Ricardo Palacio Escobar** of Miami and Medellin, Colombia — routinely paid ransomware groups for a decryption key to unlock victim data, and then charged those victims well above what he’d secretly paid the threat actors [Palacio’s indictment was reported earlier this week by [404 Media](https://www.404media.co/ransomware-fraud-attack-fbi-indictment/), but for some reason that story did not name the defendant’s company].

The indictment says the FBI set up a sting operation in which the feds were posing both as a ransomware victim company and as a fictitious ransomware group. Pretending to be victims of a cyberattack, investigators contacted RansomwareHelp and supplied the company with a copy of a phony ransomware note, saying they did not wish to pay a ransom. RansomwareHelp replied by reiterating its policy against negotiating with or making ransom payments to threat actors.

The government said Palacio soon after contacted the fake ransomware group run by the FBI and requested the lowest possible price for the decryptor. FBI investigators responded with a price of .2 bitcoin, or around $13,000 at the time. Less than 48 hours later, Palacio allegedly told agents acting as the victim company that the diagnostic assessment was successful and that the cost of decrypting the files would be $13,260.

The following day, the government alleges, Palacio messaged the fictitious ransomware group operated by the feds and asked to reduce the ransom demand to $4,000 for the purchase of a decryption tool. The indictment states that the agreed upon price was around $6,000 in bitcoin, and that Palacio charged the FBI’s fake victim firm $16,010, including an initial $2,750 diagnostic fee and the full fee of $13,260.

**Paul Ihme** is co-founder of the security firm **Soteria**. Ihme told KrebsOnSecurity that in 2024 he heard from a small accounting firm that had paid RansomwareHelp a diagnostic fee to help recover from a Lockbit ransomware infection that had locked all of their company and client data.

Ihme said RansomwareHelp sent a proposal to the victim with a recovery price of $438,880, which it claimed included “professional configuration of forensic servers,” “expert engineering hours of programming to configure decryption algorithms,” and “eight (6-hour processing cycles) related to the decryption process.”

[![](https://krebsonsecurity.com/wp-content/uploads/2026/11/ransomwarehelpproposal.png)](https://krebsonsecurity.com/wp-content/uploads/2026/11/ransomwarehelpproposal.png)

A portion of the proposal that RansomwareHelp sent to a victim accounting firm in March 2024. Click to enlarge.

The proposal stated that the recovery process involved reverse engineering the ransomware encryption using “510 preconfigured forensic servers of the maximum quantitative capacity located in different parts of the world.”

“Our programmers will inject randomly the encryption codes extracted during the forensic and cryptographic analysis using brute force processes,” the proposal claimed.

Ihme said RansomwareHelp insisted that they be allowed unrestricted remote access into the victim’s network to run their diagnostic checks and analyses, using an Anydesk remote desktop software installer. Ihme believes RansomwareHelp insisted on that remote access in part so that the company could delete all copies of the ransomware notes left by the attackers on the victim’s network.

A typical ransomware note is a plain text file that introduces the ransomware group and lays out their demands, and it includes a way to contact them — often an email address or a live chat session on a darknet website. In most cases, the attackers will leave a copy of the ransom note on every system on the victim network that gets locked.

But Ihme said a review of the company’s network at the time found only one copy of the ransom note, which was unearthed from a backup snapshot on one of the infected computers. When they connected to the Lockbit chat server with the provided user ID, they discovered that someone had already been negotiating with the Lockbit extortionists for several days.

[![](https://krebsonsecurity.com/wp-content/uploads/2026/11/lockbit-ransomwarehelp1.png)](https://krebsonsecurity.com/wp-content/uploads/2026/11/lockbit-ransomwarehelp1.png)

A screenshot of a 2024 conversation between Lockbit and RansomwareHelp, which was secretly negotiating with the extortion group. Click to enlarge.

“The charitable view would be to say that they were using Anydesk so they could grab the stuff they needed without having to walk the client through downloading and uploading a bunch of stuff,” Ihme said. “A legitimate firm would say, ‘Hey, send us a copy of the ransom note,’ which will have a link or URL to go to and chat with the threat actors. What they were doing is using that access to delete ransomware notes off the systems. The only reason they would do that is to prevent the victim from jumping into that chat itself.”

Indeed, RansomwareHelp pleaded with the Lockbit group throughout the chat not to reveal to the victim that they were negotiating. However, Lockbit quickly grew annoyed with the length of the negotiations, replying that the victims had waited too long and that the ransom demand would increase by $100,000 for every day they dithered further.

[![](https://krebsonsecurity.com/wp-content/uploads/2026/11/lockbit-ransomwarehelp2.png)](https://krebsonsecurity.com/wp-content/uploads/2026/11/lockbit-ransomwarehelp2.png)

The Lockbit representative starts raising the ransom demand after multiple negotiators begin interacting with the threat actors. Click to enlarge.

In the end, the accounting firm took Ihme’s advice and went with a more established security firm that helped them negotiate a payment to Lockbit.

“The victim told us, ‘If we don’t get this data back, our business is over’,” Ihme recalled. “They ended up paying half of what RansomwareHelp was going to charge them.”

The chats show RansomwareHelp kept pestering Lockbit to negotiate a deal even after it was clear a new negotiator was engaging with the ransomware group on the victim’s behalf.

“I tell you something, that person who is negotiating with you for the other chat is damaging the whole process,” RansomwareHelp wrote to Lockbit. “Please do not change the price. I am doing my best to achieve it.”

Ihme said RansomwareHelp primarily targeted small to medium sized businesses that weren’t particularly tech-savvy, noting that many of the technical claims made on the company’s website and in their proposal are patently farcical. For example, the proposal sent to the accounting firm said it could break six types of encryption, and then proceeded to list a number of irrelevant password hashing algorithms like SHA-256.

“If it were really true these guys could decrypt any ransomware out there, this guy would be a billionaire,” Ihme said. “They were going after people who don’t have any technical knowledge, are desperate, and don’t have anyone advising them about how any of this stuff works.”

The case against Palacio marks the latest in a string of recent prosecutions by the **U.S. Department of Justice** (DoJ) targeting security firms alleged to have conspired with fraudsters to defraud clients. In early October, the government [charged](https://krebsonsecurity.com/2026/10/fbi-arrests-founder-of-ransomware-negotiation-firm/) 54-year-old **Edward Dubrovsky**, an executive at the Canadian cybersecurity firm Cybersteward. The government has sealed the case against Dubrovsky, but he is currently facing cyber extortion and conspiracy charges.

Around the same time as Dubrovsky’s arrest, the DoJ [charged](https://www.justice.gov/opa/pr/known-cybersecurity-expert-and-owner-florida-ransomware-remediation-company-charged) **MonsterCloud CEO Zohar Pinhasi**, 50, with wire fraud and conspiracy for allegedly charging customers to remediate ransomware attacks without paying the hackers. According to charging documents, Pinhasi secretly went behind his customers’ backs and paid hackers anyway, paying ransomware groups $8 million while charging customers $19 million.

In July, **Angelo Martino**, a 41-year-old ransomware negotiator from Land O’Lakes, Florida, was [sentenced to 70 months in prison](https://www.justice.gov/opa/pr/florida-ransomware-negotiator-who-extorted-and-attacked-multiple-us-victims-sentenced-prison) for conspiring with the Blackcat/ALPHV ransomware group to extort multiple victims. According to the DoJ, Martino was paid by BlackCat attackers to provide confidential information about the negotiating position and strategy of his employer’s clients and enable the ransomware actors to maximize the ransoms paid by the victims.

*This entry was posted on Friday 20th of November 2026 07:36 PM*

[A Little Sunshine](https://krebsonsecurity.com/category/sunshine/) [Ne'er-Do-Well News](https://krebsonsecurity.com/category/neer-do-well-news/) [Ransomware](https://krebsonsecurity.com/category/ransomware/) [Web Fraud 2.0](https://krebsonsecurity.com/category/web-fraud-2-0/)

[Juan Ricardo Palacio Escobar](https://krebsonsecurity.com/tag/juan-ricardo-palacio-escobar/) [LockBit](https://krebsonsecurity.com/tag/lockbit/) [Paul Ihme](https://krebsonsecurity.com/tag/paul-ihme/) [ransomwarehelp.com](https://krebsonsecurity.com/tag/ransomwarehelp-com/) [Soteria](https://krebsonsecurity.com/tag/soteria/)

  

Post navigation

[← Attackers Used Optimizely to A/B Test Malware on Top Websites](https://krebsonsecurity.com/2026/11/attackers-used-optimizely-to-a-b-test-malware-on-top-websites/)

## 15 thoughts on “CTO of ‘RansomwareHelp’ Indicted for Wire Fraud”

1. Scott Zagoria [November 20, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662037) 

   i don’t get it. the client shouts ‘i refuse to pay these buzzards one cent!’ fine, we’ll deal with it. we won’t pay the ransom. but you know how much they demanded and we’re going to ask you to pay 20% more. it will cost you more but, heck, you’re doing the right thing. don’t pay those buzzards. and that is fraud. but were the ‘bad guys’ simply to tell the client ‘heck, it’s a shame. but there’s no other way out. you can pay one of my prominent competitors, and they’ll tell you the only thing you can do is negotiate with the bad guys. fix up the system next time. so the only difference between the fraudster and the ‘highly regarded’ intermediary is that the former doesn’t bother to convince the client there is no choice. this escobar fellow from medellin [really?] should have negotiated a discount, taken a cut off the top, and called it a day like the legitimate dudes. oh wait. that’s exactly what he did try to do…

   [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662037#respond) →
2. Jimmy [November 20, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662038) 

   The marketing copy is the tell here: a company claiming 100% recovery with proprietary cryptographic tools was doing neither, because real decryption is either possible with the attacker’s key or it is not – there is no proprietary middle ground that beats the mathematics. The markup model also poisoned the incident response itself: victims who paid a negotiator instead of the attacker directly had no idea the same group was on both sides of the transaction. Worth noting the 404 Media report apparently missed the company name; the indictment PDF is the primary source worth reading.

   [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662038#respond) →

   1. Scott Zagoria [November 21, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662052) 

      it would seem that any intermediary negotiating on behalf of a client in the dark web is operating on both sides of the transaction. i guess that was my point.

      [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662052#respond) →
   2. mealy [November 23, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662133) 

      “there is no proprietary middle ground that beats the mathematics”

      But the rubes don’t know that. They only understand #promises.

      [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662133#respond) →

      1. mealy [November 26, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662177) 

         bleepingcomputer.com/news/security/1password-customer-data-stolen-after-employee-github-account-breach/

         “BUT YOU NEED AN ONLINE PASSWORD MANAGER! Only some insane idiot would even try to go without!”  
         #promises

         [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662177#respond) →
   3. anon\_0racle [November 23, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662144) 

      The fact that the marketing targeted non-tech savvy audiences furthers this point. They dont know the math cant be broken, but will pay someone speaking confidently about their “abilities”

      [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662144#respond) →
3. Wannabe Techguy [November 21, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662043) 

   “The government has sealed the case against Dubrovsky”. I’m not too smart. Could someone explain why this is to me?

   [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662043#respond) →

   1. [BrianKrebs](http://www.krebsonsecurity.com)  Post author[November 21, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662045) 

      There are a number of reasons why prosecutors might ask a judge to seal documents in a criminal prosecution. Probably one of the most common is that there are other soon-to-be defendants that are in the orbit of the accused but not yet charged or arrested, and the government would rather not make their own job harder.

      [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662045#respond) →

      1. Wannabe Techguy [November 26, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662190) 

         Ok Thanks Brian!

         [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662190#respond) →
4. Fred Trump [November 21, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662046) 

   And who happens to be listed as a board member of ransomwarehelp, no other than Don Jr. The grifting never ends…

   [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662046#respond) →

   1. Mike K [November 23, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662140) 

      Please cite source if you aren’t just trolling. There isn’t usually a board of directors and it appears the CTO is the founder, CEO and only employee of the company.

      [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662140#respond) →
5. W. Richerche [November 21, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662048) 

   Is there any kind of running list of the companies suspected of acting as mere intermediaries doing the rounds anywhere? Not (only) the ones already indicted.

   [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662048#respond) →
6. Dennis [November 22, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662126) 

   This is probably the lowest types of human scum that profit off other humans in the moments like that. Well, aside from the ransomware actors themselves. Hope this guy gets his comeuppance in prison.

   Also the person claiming Don Jr’s involvement earlier, can you provide your sources?

   [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662126#respond) →

   1. mealy [November 23, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662132) 

      They already scrubbed their website. “Página en Mantenimiento”  
      – I picture Don Jr. trying to say it in spanish, myself.

      [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662132#respond) →

      1. asunknownas [November 23, 2026](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#comment-662135) 

         Lockbit was Infamous for greediest like [REDACT]

         [Reply](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/?replytocom=662135#respond) →

### Leave a Reply [Cancel reply](/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/#respond)

Your email address will not be published. Required fields are marked \*

Comment \*

Name \*

Email \*

Website

Δ

Advertisement

[![](/b-flashpoint/3.png)](https://flashpoint.io/ignite/vulnerability-intelligence/?utm_source=krebsonsecurity&utm_medium=display&utm_campaign=brand-vuln&utm_content=vuln-a)

  

Advertisement

  

Mailing List

[Subscribe here](/subscribe/)

Search KrebsOnSecurity

Search for:

Recent Posts

* [CTO of ‘RansomwareHelp’ Indicted for Wire Fraud](https://krebsonsecurity.com/2026/11/cto-of-ransomwarehelp-indicted-for-wire-fraud/)
* [Attackers Used Optimizely to A/B Test Malware on Top Websites](https://krebsonsecurity.com/2026/11/attackers-used-optimizely-to-a-b-test-malware-on-top-websites/)
* [Who Runs the Ransomware Group Qilin?](https://krebsonsecurity.com/2026/11/who-runs-the-ransomware-group-qilin/)
* [Microsoft Fixes Nearly 1,100 Security Vulnerabilities](https://krebsonsecurity.com/2026/11/microsoft-fixes-nearly-1100-security-vulnerabilities/)
* [Want to Rent an Internet Address at the White House?](https://krebsonsecurity.com/2026/11/want-to-rent-an-internet-address-at-the-white-house/)

Story Categories

* [A Little Sunshine](https://krebsonsecurity.com/category/sunshine/)
* [All About Skimmers](https://krebsonsecurity.com/category/all-about-skimmers/)
* [Ashley Madison breach](https://krebsonsecurity.com/category/ashley-madison-breach/)
* [Breadcrumbs](https://krebsonsecurity.com/category/breadcrumbs/)
* [Data Breaches](https://krebsonsecurity.com/category/data-breaches/)
* [DDoS-for-Hire](https://krebsonsecurity.com/category/ddos-for-hire/)
* [DOGE](https://krebsonsecurity.com/category/doge/)
* [Employment Fraud](https://krebsonsecurity.com/category/employment-fraud/)
* [How to Break Into Security](https://krebsonsecurity.com/category/how-to-break-into-security/)
* [Internet of Things (IoT)](https://krebsonsecurity.com/category/internet-of-things-iot/)
* [Latest Warnings](https://krebsonsecurity.com/category/latest-warnings/)
* [Ne'er-Do-Well News](https://krebsonsecurity.com/category/neer-do-well-news/)
* [Other](https://krebsonsecurity.com/category/other/)
* [Pharma Wars](https://krebsonsecurity.com/category/pharma-wars/)
* [Ransomware](https://krebsonsecurity.com/category/ransomware/)
* [Russia's War on Ukraine](https://krebsonsecurity.com/category/russias-war-on-ukraine/)
* [Security Tools](https://krebsonsecurity.com/category/security-tools/)
* [SIM Swapping](https://krebsonsecurity.com/category/sim-swapping/)
* [Spam Nation](https://krebsonsecurity.com/category/spam-nation/)
* [Target: Small Businesses](https://krebsonsecurity.com/category/smallbizvictims/)
* [Tax Refund Fraud](https://krebsonsecurity.com/category/tax-refund-fraud/)
* [The Coming Storm](https://krebsonsecurity.com/category/comingstorm/)
* [Time to Patch](https://krebsonsecurity.com/category/patches/)
* [Web Fraud 2.0](https://krebsonsecurity.com/category/web-fraud-2-0/)

Why So Many Top Hackers Hail from Russia

[![](https://krebsonsecurity.com/wp-content/uploads/2017/06/computered-580x389.png)](https://krebsonsecurity.com/2017/06/why-so-many-top-hackers-hail-from-russia/)

© Krebs on Security - [Mastodon](https://infosec.exchange/@briankrebs)
