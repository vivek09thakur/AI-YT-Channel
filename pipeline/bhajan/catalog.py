"""Stotras the bhajan shorts recite: verses in Devanagari with a one-line English meaning, the weekdays each deity is
worshipped on, the YouTube search that measures how much it trends, and the art directions Meta AI paints from.

Every text here is centuries old and in the public domain (Tulsidas, Adi Shankara, the Puranas, the Gita, the Vedas); the
recordings people know from YouTube are not, so the shorts recite the words with edge-tts over a synthesised drone
instead of using any recording. A "verse" is one unit of recitation (10-16 s): a pair of chaupais, a doha or one shloka.
`hi` holds the lines shown on screen (newline = line break), `en` the meaning under them.

Weekday numbers follow Python (Monday = 0). The affinities are the traditional var-deity pairing: Monday Shiva, Tuesday
and Saturday Hanuman, Wednesday Ganesha and Krishna, Thursday Vishnu and Rama, Friday the Goddess, Sunday Surya.
"""

STOTRAS = {
    'hanuman-chalisa': {
        'name': 'Hanuman Chalisa', 'name_hi': 'हनुमान चालीसा', 'deity': 'Hanuman', 'author': 'Tulsidas',
        'unit': 'Chaupai', 'unit_hi': 'चौपाई', 'first_units': 2,  # the two opening dohas come before chaupai 1
        'query': 'hanuman chalisa', 'days': {1: 3.0, 5: 3.0},
        'greeting': 'Jai Shri Ram', 'greeting_hi': 'जय श्री राम',
        'tags': ['hanumanchalisa', 'hanuman', 'bajrangbali', 'jaishriram', 'tuesday', 'bhakti'],
        'accent': (255, 150, 40),
        'art': {
            'figure': 'Lord Hanuman, the monkey god: a tall, broad, heroic figure with an orange-red body, a gentle monkey face '
                      'full of devotion, a golden crown, gold armlets and a pearl necklace, a saffron dhoti, his long tail '
                      'curving behind him, a golden mace (gada)',
            'poses': ['standing with folded hands in namaste, eyes half closed in devotion, the mace resting at his side',
                      'kneeling on one knee with folded hands, looking up in devotion, the mace on his shoulder',
                      'seated cross-legged in meditation with eyes closed, the mace lying across his lap'],
            'scenes': ['a vast dawn sky over the Himalayan peaks, golden light breaking through soft clouds, far temple spires below',
                       'the inside of an ancient stone temple lit by hundreds of oil lamps, golden haze, carved pillars',
                       'the ocean at sunset seen from a sandy shore, a golden path of light on the water, a distant island'],
        },
        'verses': [
            {'hi': 'श्रीगुरु चरन सरोज रज, निज मनु मुकुरु सुधारि।\nबरनउँ रघुबर बिमल जसु, जो दायकु फल चारि॥',
             'en': 'With the dust of my Guru\'s lotus feet I polish the mirror of my mind, and sing Rama\'s pure glory that grants the four fruits of life.'},
            {'hi': 'बुद्धिहीन तनु जानिके, सुमिरौं पवन-कुमार।\nबल बुद्धि बिद्या देहु मोहिं, हरहु कलेस बिकार॥',
             'en': 'Knowing myself to be weak of mind, I remember the Son of the Wind: give me strength, wisdom and knowledge, and take away my sorrows and faults.'},
            {'hi': 'जय हनुमान ज्ञान गुन सागर। जय कपीस तिहुँ लोक उजागर॥\nराम दूत अतुलित बल धामा। अंजनि-पुत्र पवनसुत नामा॥',
             'en': 'Hail Hanuman, ocean of wisdom and virtue, lord of the vanaras who lights up the three worlds. Messenger of Rama, home of matchless strength, son of Anjani and the Wind.'},
            {'hi': 'महाबीर बिक्रम बजरंगी। कुमति निवार सुमति के संगी॥\nकंचन बरन बिराज सुबेसा। कानन कुंडल कुंचित केसा॥',
             'en': 'Great hero, mighty as a thunderbolt, you remove evil thoughts and keep good ones company. Golden in colour, finely dressed, with earrings and curly hair.'},
            {'hi': 'हाथ बज्र औ ध्वजा बिराजै। काँधे मूँज जनेऊ साजै॥\nसंकर सुवन केसरीनंदन। तेज प्रताप महा जग बंदन॥',
             'en': 'The thunderbolt and a banner shine in your hands, the sacred thread rests on your shoulder. Son of Shiva, joy of Kesari, the whole world bows to your glory.'},
            {'hi': 'बिद्यावान गुनी अति चातुर। राम काज करिबे को आतुर॥\nप्रभु चरित्र सुनिबे को रसिया। राम लखन सीता मन बसिया॥',
             'en': 'Learned, virtuous and very clever, ever eager to do Rama\'s work. You delight in hearing of the Lord; Rama, Lakshmana and Sita live in your heart.'},
            {'hi': 'सूक्ष्म रूप धरि सियहिं दिखावा। बिकट रूप धरि लंक जरावा॥\nभीम रूप धरि असुर सँहारे। रामचंद्र के काज सँवारे॥',
             'en': 'In a tiny form you appeared before Sita; in a terrible form you burnt Lanka. In a giant form you destroyed the demons and completed Rama\'s work.'},
            {'hi': 'लाय सजीवन लखन जियाये। श्रीरघुबीर हरषि उर लाये॥\nरघुपति कीन्ही बहुत बड़ाई। तुम मम प्रिय भरतहि सम भाई॥',
             'en': 'You brought the Sanjivani herb and revived Lakshmana; Rama embraced you with joy and praised you: "You are as dear to me as my brother Bharata."'},
            {'hi': 'सहस बदन तुम्हरो जस गावैं। अस कहि श्रीपति कंठ लगावैं॥\nसनकादिक ब्रह्मादि मुनीसा। नारद सारद सहित अहीसा॥',
             'en': '"A thousand mouths sing your glory," said the Lord, holding you close. Sanaka and the sages, Brahma, Narada, Saraswati and the serpent king praise you.'},
            {'hi': 'जम कुबेर दिगपाल जहाँ ते। कबि कोबिद कहि सके कहाँ ते॥\nतुम उपकार सुग्रीवहिं कीन्हा। राम मिलाय राज पद दीन्हा॥',
             'en': 'Yama, Kubera and the guardians of the directions cannot describe you; how could poets and scholars? You helped Sugriva: you brought him to Rama and gave him his kingdom.'},
            {'hi': 'तुम्हरो मंत्र बिभीषन माना। लंकेस्वर भए सब जग जाना॥\nजुग सहस्र जोजन पर भानू। लील्यो ताहि मधुर फल जानू॥',
             'en': 'Vibhishana followed your counsel and became king of Lanka, as all the world knows. You swallowed the sun, thousands of miles away, taking it for a sweet fruit.'},
            {'hi': 'प्रभु मुद्रिका मेलि मुख माहीं। जलधि लाँघि गये अचरज नाहीं॥\nदुर्गम काज जगत के जेते। सुगम अनुग्रह तुम्हरे तेते॥',
             'en': 'With the Lord\'s ring in your mouth you leapt across the ocean - no wonder in that. Every hard task in the world becomes easy by your grace.'},
            {'hi': 'राम दुआरे तुम रखवारे। होत न आज्ञा बिनु पैसारे॥\nसब सुख लहै तुम्हारी सरना। तुम रच्छक काहू को डर ना॥',
             'en': 'You guard the door of Rama; none enters without your leave. In your refuge is every joy; with you as protector, there is nothing to fear.'},
            {'hi': 'आपन तेज सम्हारो आपै। तीनों लोक हाँक तें काँपै॥\nभूत पिसाच निकट नहिं आवै। महाबीर जब नाम सुनावै॥',
             'en': 'You alone can contain your own power; the three worlds tremble at your roar. Ghosts and evil spirits dare not come near when your name, Mahavir, is spoken.'},
            {'hi': 'नासै रोग हरै सब पीरा। जपत निरंतर हनुमत बीरा॥\nसंकट तें हनुमान छुड़ावै। मन क्रम बचन ध्यान जो लावै॥',
             'en': 'Disease is destroyed and every pain removed for one who constantly repeats the name of brave Hanuman. He frees from trouble all who remember him in thought, word and deed.'},
            {'hi': 'सब पर राम तपस्वी राजा। तिन के काज सकल तुम साजा॥\nऔर मनोरथ जो कोई लावै। सोइ अमित जीवन फल पावै॥',
             'en': 'Rama, the ascetic king, rules over all, and you carry out all his work. Whoever brings any other wish to you receives the boundless fruit of life.'},
            {'hi': 'चारों जुग परताप तुम्हारा। है परसिद्ध जगत उजियारा॥\nसाधु संत के तुम रखवारे। असुर निकंदन राम दुलारे॥',
             'en': 'Your glory shines through all four ages; your light fills the world. Protector of saints and sages, destroyer of demons, beloved of Rama.'},
            {'hi': 'अष्ट सिद्धि नौ निधि के दाता। अस बर दीन जानकी माता॥\nराम रसायन तुम्हरे पासा। सदा रहो रघुपति के दासा॥',
             'en': 'Mother Sita granted you the boon to give the eight powers and nine treasures. You hold the elixir of Rama\'s name and remain forever his servant.'},
            {'hi': 'तुम्हरे भजन राम को पावै। जनम जनम के दुख बिसरावै॥\nअंत काल रघुबर पुर जाई। जहाँ जन्म हरि-भक्त कहाई॥',
             'en': 'Singing of you, one reaches Rama and forgets the sorrows of many births. At the end one goes to Rama\'s abode, and is known thereafter as a devotee of Hari.'},
            {'hi': 'और देवता चित्त न धरई। हनुमत सेइ सर्ब सुख करई॥\nसंकट कटै मिटै सब पीरा। जो सुमिरै हनुमत बलबीरा॥',
             'en': 'One need hold no other god in mind: serving Hanuman brings every happiness. All troubles end and all pain is gone for one who remembers the mighty Hanuman.'},
            {'hi': 'जय जय जय हनुमान गोसाईं। कृपा करहु गुरुदेव की नाईं॥\nजो सत बार पाठ कर कोई। छूटहि बंदि महा सुख होई॥',
             'en': 'Victory, victory, victory to Lord Hanuman! Bless me as a Guru blesses. Whoever recites this a hundred times is freed from bondage and finds great joy.'},
            {'hi': 'जो यह पढ़ै हनुमान चालीसा। होय सिद्धि साखी गौरीसा॥\nतुलसीदास सदा हरि चेरा। कीजै नाथ हृदय महँ डेरा॥',
             'en': 'Whoever reads this Hanuman Chalisa attains fulfilment, Shiva himself is witness. Tulsidas, ever a servant of Hari, prays: Lord, make your home in my heart.'},
            {'hi': 'पवनतनय संकट हरन, मंगल मूरति रूप।\nराम लखन सीता सहित, हृदय बसहु सुर भूप॥',
             'en': 'Son of the Wind, remover of troubles, embodiment of blessings: with Rama, Lakshmana and Sita, dwell in my heart, king of the gods.'},
        ],
    },
    'vishnu-stotram': {
        'name': 'Vishnu Stotram', 'name_hi': 'विष्णु स्तोत्र', 'deity': 'Vishnu', 'author': 'the Puranas',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'vishnu stotram', 'days': {3: 3.0, 2: 0.5},
        'greeting': 'Om Namo Narayanaya', 'greeting_hi': 'ॐ नमो नारायणाय',
        'tags': ['vishnu', 'vishnustotram', 'narayana', 'thursday', 'bhakti', 'hari'],
        'accent': (255, 196, 70),
        'art': {
            'figure': 'Lord Vishnu: a serene four-armed god with smooth deep-blue skin, a tall golden crown, yellow silk garments, '
                      'a garland of fresh flowers, holding the conch, the discus, the mace and a lotus, with a calm compassionate smile',
            'poses': ['standing gracefully, one hand raised in blessing',
                      'reclining on the coils of the great serpent Shesha, resting on one elbow, eyes half closed',
                      'seated on a lotus in meditation, eyes closed, hands in his lap'],
            'scenes': ['the cosmic ocean of milk under a starry indigo sky, soft golden light on calm water, lotus flowers floating',
                       'a golden celestial palace among clouds at dawn, pillars and domes glowing, rays of light',
                       'a calm river at sunrise lined with lotus flowers and a distant temple, mist and golden light'],
        },
        'verses': [
            {'hi': 'शान्ताकारं भुजगशयनं पद्मनाभं सुरेशं\nविश्वाधारं गगनसदृशं मेघवर्णं शुभाङ्गम्।',
             'en': 'Of peaceful form, resting on the serpent, lotus in his navel, lord of the gods; the support of the universe, vast as the sky, cloud-coloured, of auspicious limbs.'},
            {'hi': 'लक्ष्मीकान्तं कमलनयनं योगिभिर्ध्यानगम्यं\nवन्दे विष्णुं भवभयहरं सर्वलोकैकनाथम्॥',
             'en': 'Beloved of Lakshmi, lotus-eyed, reached by yogis in meditation: I bow to Vishnu, who removes the fear of worldly life, the one lord of all the worlds.'},
            {'hi': 'मङ्गलम् भगवान विष्णुः, मङ्गलम् गरुडध्वजः।\nमङ्गलम् पुण्डरीकाक्षः, मङ्गलाय तनो हरिः॥',
             'en': 'Auspicious is Lord Vishnu, auspicious is he whose banner bears Garuda, auspicious is the lotus-eyed one; may Hari grant us all that is good.'},
            {'hi': 'सशङ्खचक्रं सकिरीटकुण्डलं सपीतवस्त्रं सरसीरुहेक्षणम्।\nसहारवक्षःस्थलशोभिकौस्तुभं नमामि विष्णुं शिरसा चतुर्भुजम्॥',
             'en': 'With conch and discus, crown and earrings, yellow robes and lotus eyes, the Kaustubha jewel shining on his garlanded chest: I bow my head to four-armed Vishnu.'},
            {'hi': 'नमः समस्तभूतानामादिभूताय भूभृते।\nअनेकरूपरूपाय विष्णवे प्रभविष्णवे॥',
             'en': 'Salutations to Vishnu, the first of all beings, who bears the earth, who takes countless forms, the all-powerful lord.'},
            {'hi': 'वनमाली गदी शार्ङ्गी शङ्खी चक्री च नन्दकी।\nश्रीमान् नारायणो विष्णुर्वासुदेवोऽभिरक्षतु॥',
             'en': 'He who wears the forest garland and bears the mace, the bow Sharnga, the conch, the discus and the sword Nandaka: may Narayana, Vishnu, Vasudeva protect us.'},
            {'hi': 'कायेन वाचा मनसेन्द्रियैर्वा बुद्ध्यात्मना वा प्रकृतेः स्वभावात्।\nकरोमि यद्यत् सकलं परस्मै नारायणायेति समर्पयामि॥',
             'en': 'Whatever I do with body, speech, mind or senses, with intellect or soul, or by the habit of my nature - all of it I offer to the supreme Narayana.'},
            {'hi': 'ॐ नमो भगवते वासुदेवाय॥\nॐ नमो नारायणाय॥',
             'en': 'Om, salutations to Lord Vasudeva. Om, salutations to Narayana.'},
        ],
    },
    'shiva-stotram': {
        'name': 'Shiva Stotram', 'name_hi': 'शिव स्तोत्र', 'deity': 'Shiva', 'author': 'Adi Shankara and the Vedas',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'shiv stotram', 'days': {0: 3.0, 5: 0.8},
        'greeting': 'Om Namah Shivaya', 'greeting_hi': 'ॐ नमः शिवाय',
        'tags': ['shiva', 'mahadev', 'omnamahshivaya', 'monday', 'bholenath', 'bhakti'],
        'accent': (170, 215, 255),
        'art': {
            'figure': 'Lord Shiva: a calm ascetic god with ash-grey skin tinged blue, matted hair piled high with a crescent moon '
                      'and a stream of the Ganga, a third eye on his forehead, a cobra around his neck, rudraksha beads, a tiger skin, '
                      'holding a trident with a small drum',
            'poses': ['seated cross-legged in deep meditation on a rock, eyes closed, hands in his lap',
                      'standing tall with the trident, one hand raised in blessing, serene face',
                      'seated in meditation with eyes closed, a faint smile, the trident planted beside him'],
            'scenes': ['Mount Kailash at dawn, a snowy peak glowing gold and pink against a deep blue sky, a still lake below',
                       'a cave shrine lit by oil lamps with a stone Shiva lingam garlanded with flowers, soft golden haze',
                       'the Ganga flowing through the Himalayas under a crescent moon, mist and silver light'],
        },
        'verses': [
            {'hi': 'कर्पूरगौरं करुणावतारं संसारसारं भुजगेन्द्रहारम्।\nसदा वसन्तं हृदयारविन्दे भवं भवानीसहितं नमामि॥',
             'en': 'White as camphor, compassion incarnate, the essence of the world, garlanded with the king of serpents: I bow to Shiva with Bhavani, who ever dwells in the lotus of the heart.'},
            {'hi': 'ॐ त्र्यम्बकं यजामहे सुगन्धिं पुष्टिवर्धनम्।\nउर्वारुकमिव बन्धनान्मृत्योर्मुक्षीय माऽमृतात्॥',
             'en': 'We worship the three-eyed one, fragrant, who nourishes all. As a ripe cucumber slips from its stem, may he free us from death - not from immortality.'},
            {'hi': 'नागेन्द्रहाराय त्रिलोचनाय भस्माङ्गरागाय महेश्वराय।\nनित्याय शुद्धाय दिगम्बराय तस्मै नकाराय नमः शिवाय॥',
             'en': 'To the one garlanded with the serpent king, three-eyed, smeared with ash, the great lord; eternal, pure, clothed in the sky: to that "Na", salutations to Shiva.'},
            {'hi': 'मन्दाकिनीसलिलचन्दनचर्चिताय नन्दीश्वरप्रमथनाथमहेश्वराय।\nमन्दारपुष्पबहुपुष्पसुपूजिताय तस्मै मकाराय नमः शिवाय॥',
             'en': 'To the one anointed with Ganga water and sandal paste, lord of Nandi and the ganas, the great lord, worshipped with mandara and many flowers: to that "Ma", salutations to Shiva.'},
            {'hi': 'शिवाय गौरीवदनाब्जवृन्दसूर्याय दक्षाध्वरनाशकाय।\nश्रीनीलकण्ठाय वृषध्वजाय तस्मै शिकाराय नमः शिवाय॥',
             'en': 'To the auspicious one, the sun that opens the lotus of Gauri\'s face, destroyer of Daksha\'s sacrifice, the blue-throated, whose banner is the bull: to that "Shi", salutations to Shiva.'},
            {'hi': 'वसिष्ठकुम्भोद्भवगौतमार्यमुनीन्द्रदेवार्चितशेखराय।\nचन्द्रार्कवैश्वानरलोचनाय तस्मै वकाराय नमः शिवाय॥',
             'en': 'To the one whose crest is worshipped by Vasishtha, Agastya, Gautama and the gods, whose eyes are the moon, the sun and fire: to that "Va", salutations to Shiva.'},
            {'hi': 'यक्षस्वरूपाय जटाधराय पिनाकहस्ताय सनातनाय।\nदिव्याय देवाय दिगम्बराय तस्मै यकाराय नमः शिवाय॥',
             'en': 'To the one who took the form of a yaksha, with matted hair, the bow Pinaka in hand, eternal; divine, radiant, clothed in the sky: to that "Ya", salutations to Shiva.'},
            {'hi': 'नमामीशमीशान निर्वाणरूपं विभुं व्यापकं ब्रह्म वेदस्वरूपम्।\nनिजं निर्गुणं निर्विकल्पं निरीहं चिदाकाशमाकाशवासं भजेऽहम्॥',
             'en': 'I bow to the Lord, Ishana, the form of liberation, all-pervading Brahman, the essence of the Vedas; beyond qualities, beyond change, desireless, the sky of consciousness - him I worship.'},
        ],
    },
    'krishna-stotram': {
        'name': 'Krishna Stotram', 'name_hi': 'कृष्ण स्तोत्र', 'deity': 'Krishna', 'author': 'Vallabhacharya and the Gita',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'krishna bhajan', 'days': {2: 2.5, 3: 0.8},
        'greeting': 'Hare Krishna', 'greeting_hi': 'हरे कृष्ण',
        'tags': ['krishna', 'harekrishna', 'radhakrishna', 'bhagavadgita', 'bhakti', 'wednesday'],
        'accent': (255, 200, 90),
        'art': {
            'figure': 'Lord Krishna: a graceful youth with smooth deep-blue skin, a peacock feather in his crown, yellow silk garments, '
                      'a garland of flowers, gold ornaments, holding a bamboo flute, with a gentle loving smile',
            'poses': ['standing with crossed legs playing the flute, head tilted gently',
                      'standing with the flute lowered in one hand, the other raised in blessing',
                      'seated on a rock under a tree holding the flute, looking tenderly ahead'],
            'scenes': ['the banks of the Yamuna at dusk, a great kadamba tree, peacocks, soft golden-violet light, lotus flowers on the river',
                       'the green groves of Vrindavan at dawn, sunlight through leaves, a cow grazing far away, golden mist',
                       'a moonlit forest clearing with fireflies and blossoms, silver and gold light'],
        },
        'verses': [
            {'hi': 'वसुदेवसुतं देवं कंसचाणूरमर्दनम्।\nदेवकीपरमानन्दं कृष्णं वन्दे जगद्गुरुम्॥',
             'en': 'I bow to Krishna, son of Vasudeva, destroyer of Kamsa and Chanura, the supreme joy of Devaki, the teacher of the world.'},
            {'hi': 'कृष्णाय वासुदेवाय हरये परमात्मने।\nप्रणतक्लेशनाशाय गोविन्दाय नमो नमः॥',
             'en': 'To Krishna, Vasudeva, Hari, the supreme self, who destroys the sorrows of those who bow to him: to Govinda, salutations again and again.'},
            {'hi': 'अधरं मधुरं वदनं मधुरं नयनं मधुरं हसितं मधुरम्।\nहृदयं मधुरं गमनं मधुरं मधुराधिपतेरखिलं मधुरम्॥',
             'en': 'Sweet are his lips, sweet his face, sweet his eyes, sweet his smile; sweet his heart, sweet his walk - everything about the Lord of sweetness is sweet.'},
            {'hi': 'वचनं मधुरं चरितं मधुरं वसनं मधुरं वलितं मधुरम्।\nचलितं मधुरं भ्रमितं मधुरं मधुराधिपतेरखिलं मधुरम्॥',
             'en': 'Sweet are his words, sweet his deeds, sweet his dress, sweet his posture; sweet his movement, sweet his wandering - everything about the Lord of sweetness is sweet.'},
            {'hi': 'मूकं करोति वाचालं पङ्गुं लङ्घयते गिरिम्।\nयत्कृपा तमहं वन्दे परमानन्दमाधवम्॥',
             'en': 'By his grace the mute speak and the lame cross mountains: I bow to Madhava, the supreme bliss.'},
            {'hi': 'यदा यदा हि धर्मस्य ग्लानिर्भवति भारत।\nअभ्युत्थानमधर्मस्य तदात्मानं सृजाम्यहम्॥',
             'en': 'Whenever righteousness declines, O Bharata, and unrighteousness rises, then I bring myself into being.'},
            {'hi': 'परित्राणाय साधूनां विनाशाय च दुष्कृताम्।\nधर्मसंस्थापनार्थाय सम्भवामि युगे युगे॥',
             'en': 'To protect the good, to destroy the wicked and to establish righteousness, I am born age after age.'},
            {'hi': 'हरे कृष्ण हरे कृष्ण कृष्ण कृष्ण हरे हरे।\nहरे राम हरे राम राम राम हरे हरे॥',
             'en': 'The great mantra: the names of Hari, Krishna and Rama, chanted for the joy of the soul.'},
        ],
    },
    'ganesh-stotram': {
        'name': 'Ganesh Stotram', 'name_hi': 'गणेश स्तोत्र', 'deity': 'Ganesha', 'author': 'the Puranas',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'ganesh mantra', 'days': {2: 2.5, 1: 0.6},
        'greeting': 'Ganpati Bappa Morya', 'greeting_hi': 'गणपति बाप्पा मोरया',
        'tags': ['ganesha', 'ganpati', 'ganpatibappamorya', 'vakratunda', 'bhakti', 'wednesday'],
        'accent': (255, 170, 60),
        'art': {
            'figure': 'Lord Ganesha: a plump, kind elephant-headed god with warm orange-red skin, one tusk, large gentle ears, a golden '
                      'crown, a red silk dhoti, gold ornaments, four arms holding a lotus, an axe, a noose and a bowl of sweets (modak)',
            'poses': ['seated on a lotus throne, one hand raised in blessing, a small mouse at his feet',
                      'standing with one hand raised in blessing and a bowl of modaks in another',
                      'seated cross-legged with eyes half closed in a gentle smile, hands resting on his knees'],
            'scenes': ['a temple courtyard at dawn strewn with marigolds, oil lamps burning, red and gold banners, soft golden light',
                       'a lotus pond at sunrise with pink lotuses and golden mist, a stone shrine in the distance',
                       'a festive hall glowing with lamps, garlands of marigold and mango leaves, red silk drapes'],
        },
        'verses': [
            {'hi': 'वक्रतुण्ड महाकाय सूर्यकोटि समप्रभ।\nनिर्विघ्नं कुरु मे देव सर्वकार्येषु सर्वदा॥',
             'en': 'O lord with the curved trunk and mighty body, bright as ten million suns: make all my works free of obstacles, always.'},
            {'hi': 'गजाननं भूतगणादिसेवितं कपित्थजम्बूफलचारुभक्षणम्।\nउमासुतं शोकविनाशकारकं नमामि विघ्नेश्वरपादपङ्कजम्॥',
             'en': 'The elephant-faced one, served by the ganas, who delights in wood-apple and jamun fruit, son of Uma, destroyer of sorrow: I bow to the lotus feet of the lord of obstacles.'},
            {'hi': 'शुक्लाम्बरधरं विष्णुं शशिवर्णं चतुर्भुजम्।\nप्रसन्नवदनं ध्यायेत् सर्वविघ्नोपशान्तये॥',
             'en': 'Clad in white, all-pervading, moon-coloured, four-armed, with a cheerful face: meditate on him for the removal of every obstacle.'},
            {'hi': 'अगजाननपद्मार्कं गजाननमहर्निशम्।\nअनेकदन्तं भक्तानामेकदन्तमुपास्महे॥',
             'en': 'The sun that makes the lotus of Parvati\'s face bloom, the elephant-faced one, who grants many boons to his devotees: we worship Ekadanta day and night.'},
            {'hi': 'ॐ एकदन्ताय विद्महे वक्रतुण्डाय धीमहि।\nतन्नो दन्तिः प्रचोदयात्॥',
             'en': 'The Ganesha Gayatri: we know the one-tusked lord, we meditate on the one with the curved trunk; may that lord inspire our minds.'},
            {'hi': 'ॐ गं गणपतये नमः॥\nॐ श्री गणेशाय नमः॥',
             'en': 'Om Gam, salutations to Ganapati. Om, salutations to Shri Ganesha.'},
        ],
    },
    'durga-stotram': {
        'name': 'Durga Stotram', 'name_hi': 'दुर्गा स्तोत्र', 'deity': 'Durga', 'author': 'the Devi Mahatmya',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'durga stotram', 'days': {4: 2.5, 1: 1.0},
        'greeting': 'Jai Mata Di', 'greeting_hi': 'जय माता दी',
        'tags': ['durga', 'jaimatadi', 'devi', 'shakti', 'navratri', 'bhakti', 'friday'],
        'accent': (255, 120, 90),
        'art': {
            'figure': 'Goddess Durga: a radiant, powerful goddess with golden skin, a tall golden crown, a red and gold sari, many arms '
                      'holding a trident, a sword, a discus, a conch, a bow and a lotus, a serene fierce face with large eyes, seated on a lion',
            'poses': ['seated on a roaring lion, weapons raised, one hand in blessing',
                      'standing beside her lion, trident in hand, one palm raised in blessing',
                      'seated on a lotus with the lion resting at her feet, calm face, hands in blessing'],
            'scenes': ['a red and gold dawn sky over mountains, clouds lit from below, a temple on a high hill',
                       'a shrine glowing with hundreds of lamps and red hibiscus flowers, red silk and gold',
                       'a night sky full of stars over a still lake, a crescent moon, soft red-gold glow at the horizon'],
        },
        'verses': [
            {'hi': 'या देवी सर्वभूतेषु शक्तिरूपेण संस्थिता।\nनमस्तस्यै नमस्तस्यै नमस्तस्यै नमो नमः॥',
             'en': 'To the Goddess who dwells in all beings as power: salutations to her, salutations to her, salutations to her, again and again.'},
            {'hi': 'या देवी सर्वभूतेषु मातृरूपेण संस्थिता।\nनमस्तस्यै नमस्तस्यै नमस्तस्यै नमो नमः॥',
             'en': 'To the Goddess who dwells in all beings as the Mother: salutations to her, again and again.'},
            {'hi': 'या देवी सर्वभूतेषु बुद्धिरूपेण संस्थिता।\nनमस्तस्यै नमस्तस्यै नमस्तस्यै नमो नमः॥',
             'en': 'To the Goddess who dwells in all beings as intelligence: salutations to her, again and again.'},
            {'hi': 'सर्वमङ्गलमाङ्गल्ये शिवे सर्वार्थसाधिके।\nशरण्ये त्र्यम्बके गौरि नारायणि नमोऽस्तु ते॥',
             'en': 'O auspicious one among all that is auspicious, giver of every goal, our refuge, three-eyed Gauri, Narayani: salutations to you.'},
            {'hi': 'शरणागतदीनार्तपरित्राणपरायणे।\nसर्वस्यार्तिहरे देवि नारायणि नमोऽस्तु ते॥',
             'en': 'O you who are devoted to saving the helpless and the suffering who seek your refuge, remover of everyone\'s pain, Narayani: salutations to you.'},
            {'hi': 'सर्वस्वरूपे सर्वेशे सर्वशक्तिसमन्विते।\nभयेभ्यस्त्राहि नो देवि दुर्गे देवि नमोऽस्तु ते॥',
             'en': 'O you who are all forms, ruler of all, endowed with all powers: save us from every fear, O Durga; salutations to you.'},
            {'hi': 'जयन्ती मङ्गला काली भद्रकाली कपालिनी।\nदुर्गा क्षमा शिवा धात्री स्वाहा स्वधा नमोऽस्तु ते॥',
             'en': 'Jayanti, Mangala, Kali, Bhadrakali, Kapalini, Durga, Kshama, Shiva, Dhatri, Swaha, Swadha: salutations to you.'},
        ],
    },
    'lakshmi-stotram': {
        'name': 'Mahalakshmi Stotram', 'name_hi': 'महालक्ष्मी स्तोत्र', 'deity': 'Lakshmi', 'author': 'the Padma Purana',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'lakshmi mantra', 'days': {4: 2.5},
        'greeting': 'Om Shri Mahalakshmyai Namah', 'greeting_hi': 'ॐ श्री महालक्ष्म्यै नमः',
        'tags': ['lakshmi', 'mahalakshmi', 'lakshmimantra', 'diwali', 'bhakti', 'friday'],
        'accent': (255, 180, 120),
        'art': {
            'figure': 'Goddess Lakshmi: a gracious golden-skinned goddess in a red and gold sari, a golden crown, four arms, two holding pink '
                      'lotuses and one pouring gold coins, one raised in blessing, seated on a large pink lotus, a gentle smile',
            'poses': ['seated on a pink lotus, gold coins pouring from one hand, one palm raised in blessing',
                      'standing on a lotus holding two lotuses, one hand in blessing',
                      'seated on a lotus with two white elephants pouring water behind her, hands in blessing'],
            'scenes': ['a lotus lake at dawn, pink lotuses and golden mist, a far temple, warm light',
                       'a home shrine for Diwali: rows of clay lamps, marigold garlands, a rangoli, warm golden glow',
                       'a celestial garden with golden trees and lotus pools under a soft pink-gold sky'],
        },
        'verses': [
            {'hi': 'नमस्तेऽस्तु महामाये श्रीपीठे सुरपूजिते।\nशङ्खचक्रगदाहस्ते महालक्ष्मि नमोऽस्तु ते॥',
             'en': 'Salutations to you, great Maya, who sit on the seat of Shri, worshipped by the gods; with conch, discus and mace in hand: Mahalakshmi, salutations to you.'},
            {'hi': 'नमस्ते गरुडारूढे कोलासुरभयङ्करि।\nसर्वपापहरे देवि महालक्ष्मि नमोऽस्तु ते॥',
             'en': 'Salutations to you who ride on Garuda, terror of the demon Kola, remover of all sins: Mahalakshmi, salutations to you.'},
            {'hi': 'सर्वज्ञे सर्ववरदे सर्वदुष्टभयङ्करि।\nसर्वदुःखहरे देवि महालक्ष्मि नमोऽस्तु ते॥',
             'en': 'All-knowing, giver of every boon, terror to all the wicked, remover of every sorrow: Mahalakshmi, salutations to you.'},
            {'hi': 'सिद्धिबुद्धिप्रदे देवि भुक्तिमुक्तिप्रदायिनि।\nमन्त्रमूर्ते सदा देवि महालक्ष्मि नमोऽस्तु ते॥',
             'en': 'Giver of success and wisdom, of enjoyment and liberation, embodiment of the mantra: Mahalakshmi, salutations to you.'},
            {'hi': 'आद्यन्तरहिते देवि आद्यशक्तिमहेश्वरि।\nयोगजे योगसम्भूते महालक्ष्मि नमोऽस्तु ते॥',
             'en': 'Without beginning or end, primal power, great goddess, born of yoga and the source of yoga: Mahalakshmi, salutations to you.'},
            {'hi': 'ॐ महालक्ष्म्यै च विद्महे विष्णुपत्न्यै च धीमहि।\nतन्नो लक्ष्मीः प्रचोदयात्॥',
             'en': 'The Lakshmi Gayatri: we know Mahalakshmi, we meditate on the consort of Vishnu; may Lakshmi inspire our minds.'},
        ],
    },
    'ram-stuti': {
        'name': 'Shri Ram Stuti', 'name_hi': 'श्रीराम स्तुति', 'deity': 'Rama', 'author': 'Tulsidas',
        'unit': 'Verse', 'unit_hi': 'पद', 'first_units': 0,
        'query': 'shri ram stuti', 'days': {3: 1.5, 6: 1.5, 1: 0.5},
        'greeting': 'Jai Shri Ram', 'greeting_hi': 'जय श्री राम',
        'tags': ['ram', 'jaishriram', 'ramstuti', 'ayodhya', 'bhakti', 'ramayana'],
        'accent': (255, 190, 80),
        'art': {
            'figure': 'Lord Rama: a noble prince with smooth blue-green skin, a golden crown, yellow silk garments, a garland of '
                      'flowers, a great bow in one hand and an arrow in the other, a calm gentle face with lotus eyes',
            'poses': ['standing tall with the bow, one hand raised in blessing',
                      'standing with the bow lowered, both hands in a gesture of blessing, serene face',
                      'seated on a throne with the bow beside him, hands resting calmly'],
            'scenes': ['the golden city of Ayodhya at dawn, domes and temple spires glowing, the Sarayu river in front',
                       'a forest hermitage at sunrise, tall trees, deer, a thatched hut and golden mist',
                       'a grand palace hall lit by lamps, red and gold drapes, marble pillars'],
        },
        'verses': [
            {'hi': 'श्रीरामचन्द्र कृपालु भजु मन हरण भवभय दारुणम्।\nनवकंज लोचन कंज मुख कर कंज पद कंजारुणम्॥',
             'en': 'O mind, worship the gracious Ramachandra, who removes the terrible fear of worldly life; his eyes are fresh lotuses, his face, hands and feet the red of lotuses.'},
            {'hi': 'कंदर्प अगणित अमित छवि नवनील नीरद सुन्दरम्।\nपटपीत मानहुँ तड़ित रुचि शुचि नौमि जनक सुतावरम्॥',
             'en': 'His beauty surpasses countless gods of love; he is lovely as a fresh dark raincloud, his yellow robe like lightning. I bow to the pure Lord, husband of Janaka\'s daughter.'},
            {'hi': 'भजु दीनबन्धु दिनेश दानव दैत्यवंश निकन्दनम्।\nरघुनन्द आनन्दकन्द कोशलचन्द दशरथ नन्दनम्॥',
             'en': 'Worship the friend of the poor, bright as the sun, destroyer of the demon clans; the joy of the Raghus, the root of bliss, the moon of Kosala, the son of Dasharatha.'},
            {'hi': 'सिर मुकुट कुण्डल तिलक चारु उदारु अङ्ग विभूषणम्।\nआजानुभुज शर चापधर सङ्ग्राम जित खरदूषणम्॥',
             'en': 'A crown on his head, earrings, a graceful tilak, ornaments on his noble limbs; arms reaching his knees, bow and arrow in hand, victor over Khara and Dushana in battle.'},
            {'hi': 'इति वदति तुलसीदास शङ्कर शेष मुनि मन रञ्जनम्।\nमम हृदय कञ्ज निवास कुरु कामादि खलदल गञ्जनम्॥',
             'en': 'So says Tulsidas: O delight of the minds of Shiva, Shesha and the sages, dwell in the lotus of my heart and destroy the host of desire and other evils.'},
            {'hi': 'रामाय रामभद्राय रामचन्द्राय वेधसे।\nरघुनाथाय नाथाय सीतायाः पतये नमः॥',
             'en': 'Salutations to Rama, the gracious Rama, Ramachandra, the creator; to the lord of the Raghus, the lord, the husband of Sita.'},
            {'hi': 'श्रीराम राम रामेति रमे रामे मनोरमे।\nसहस्रनाम तत्तुल्यं रामनाम वरानने॥',
             'en': 'Shiva to Parvati: "I delight in the beautiful name Rama, Rama, Rama - the single name of Rama equals the thousand names of Vishnu, O fair-faced one."'},
            {'hi': 'लोकाभिरामं रणरङ्गधीरं राजीवनेत्रं रघुवंशनाथम्।\nकारुण्यरूपं करुणाकरं तं श्रीरामचन्द्रं शरणं प्रपद्ये॥',
             'en': 'Delight of the world, steadfast in battle, lotus-eyed lord of the Raghu line, compassion itself, the source of mercy: in that Ramachandra I take refuge.'},
        ],
    },
    'surya-mantra': {
        'name': 'Surya Mantra', 'name_hi': 'सूर्य मंत्र', 'deity': 'Surya', 'author': 'the Vedas and the Ramayana',
        'unit': 'Mantra', 'unit_hi': 'मंत्र', 'first_units': 0,
        'query': 'surya mantra', 'days': {6: 3.0},
        'greeting': 'Om Suryaya Namah', 'greeting_hi': 'ॐ सूर्याय नमः',
        'tags': ['surya', 'suryamantra', 'gayatrimantra', 'adityahridayam', 'sunday', 'bhakti'],
        'accent': (255, 160, 50),
        'art': {
            'figure': 'Surya, the sun god: a radiant golden-skinned god with a blazing halo of light, a golden crown, red and gold garments, '
                      'holding two lotus flowers, standing in a golden chariot drawn by seven horses',
            'poses': ['standing in his chariot with the seven horses, lotuses in both hands, a blazing halo',
                      'standing with lotuses in both hands, one palm raised in blessing, a sun disc behind his head',
                      'seated on a lotus holding two lotuses, the sun blazing behind him'],
            'scenes': ['sunrise over the Ganga at Varanasi, the ghats and temple spires in silhouette, golden water',
                       'a golden dawn sky with rays breaking through clouds over green hills and a river',
                       'the sun rising over the sea, a golden path on the waves, a lone temple on the shore'],
        },
        'verses': [
            {'hi': 'ॐ भूर्भुवः स्वः। तत्सवितुर्वरेण्यं\nभर्गो देवस्य धीमहि। धियो यो नः प्रचोदयात्॥',
             'en': 'The Gayatri mantra: we meditate on the adorable light of the divine Sun, source of the three worlds; may it inspire our minds.'},
            {'hi': 'जपाकुसुमसङ्काशं काश्यपेयं महाद्युतिम्।\nतमोऽरिं सर्वपापघ्नं प्रणतोऽस्मि दिवाकरम्॥',
             'en': 'Red as the hibiscus flower, son of Kashyapa, of great brilliance, enemy of darkness, destroyer of all sins: I bow to the maker of the day.'},
            {'hi': 'आदित्यहृदयं पुण्यं सर्वशत्रुविनाशनम्।\nजयावहं जपेन्नित्यमक्षय्यं परमं शिवम्॥',
             'en': 'From the Aditya Hridayam: this holy hymn to the Sun destroys all enemies, brings victory, and is imperishable and supremely auspicious - recite it every day.'},
            {'hi': 'नमः पूर्वाय गिरये पश्चिमायाद्रये नमः।\nज्योतिर्गणानां पतये दिनाधिपतये नमः॥',
             'en': 'Salutations to the lord of the eastern mountain and of the western mountain, to the lord of all the lights of the sky, to the lord of the day.'},
            {'hi': 'ॐ ह्रां ह्रीं ह्रौं सः सूर्याय नमः॥\nॐ घृणिः सूर्याय नमः॥',
             'en': 'The seed mantras of the Sun: Om, salutations to Surya, the radiant one.'},
        ],
    },
    'morning-prayers': {
        'name': 'Morning Prayers', 'name_hi': 'प्रातः स्मरण', 'deity': 'the divine', 'author': 'the Vedas and the Upanishads',
        'unit': 'Shloka', 'unit_hi': 'श्लोक', 'first_units': 0,
        'query': 'morning mantra', 'days': {0: 0.8, 1: 0.8, 2: 0.8, 3: 0.8, 4: 0.8, 5: 0.8, 6: 1.2},
        'greeting': 'Om Shanti Shanti Shanti', 'greeting_hi': 'ॐ शान्तिः शान्तिः शान्तिः',
        'tags': ['morningmantra', 'shanti', 'sanskrit', 'mantra', 'meditation', 'bhakti'],
        'accent': (255, 210, 120),
        'art': {
            'figure': 'a tall polished brass oil lamp (diya) with five lit flames, garlanded with marigolds, pink lotus flowers and a '
                      'conch shell arranged at its base, warm golden light',
            'poses': ['the lamp standing upright with all flames lit, flowers at its base',
                      'the lamp with a small brass bell beside it and lotus flowers',
                      'the lamp surrounded by small clay lamps and marigold petals'],
            'scenes': ['sunrise over the Ganga, mist on the water, temple spires and a boat in silhouette, golden light',
                       'a quiet home shrine at dawn, a window with the rising sun, flowers and incense smoke',
                       'a mountain lake at first light, pink and gold sky, still water, a small shrine on the shore'],
        },
        'verses': [
            {'hi': 'कराग्रे वसते लक्ष्मीः करमध्ये सरस्वती।\nकरमूले तु गोविन्दः प्रभाते करदर्शनम्॥',
             'en': 'At the tips of the hands dwells Lakshmi, in the middle Saraswati, at the base Govinda: so one looks at the hands on waking.'},
            {'hi': 'समुद्रवसने देवि पर्वतस्तनमण्डले।\nविष्णुपत्नि नमस्तुभ्यं पादस्पर्शं क्षमस्व मे॥',
             'en': 'O Earth, clothed by the oceans, whose breasts are the mountains, consort of Vishnu: salutations to you; forgive me for touching you with my feet.'},
            {'hi': 'ब्रह्मा मुरारिस्त्रिपुरान्तकारी भानुः शशी भूमिसुतो बुधश्च।\nगुरुश्च शुक्रः शनिराहुकेतवः कुर्वन्तु सर्वे मम सुप्रभातम्॥',
             'en': 'May Brahma, Vishnu and Shiva, the Sun, the Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu and Ketu all make my morning auspicious.'},
            {'hi': 'ॐ असतो मा सद्गमय। तमसो मा ज्योतिर्गमय।\nमृत्योर्मा अमृतं गमय॥',
             'en': 'Lead me from the unreal to the real, from darkness to light, from death to immortality.'},
            {'hi': 'ॐ सह नाववतु। सह नौ भुनक्तु। सह वीर्यं करवावहै।\nतेजस्वि नावधीतमस्तु मा विद्विषावहै॥',
             'en': 'May we be protected together, nourished together, work together with great energy; may our learning be bright, and may we never quarrel.'},
            {'hi': 'त्वमेव माता च पिता त्वमेव त्वमेव बन्धुश्च सखा त्वमेव।\nत्वमेव विद्या द्रविणं त्वमेव त्वमेव सर्वं मम देवदेव॥',
             'en': 'You alone are my mother and father, you alone my kin and friend; you alone are knowledge and wealth; you are my all, O God of gods.'},
            {'hi': 'सर्वे भवन्तु सुखिनः सर्वे सन्तु निरामयाः।\nसर्वे भद्राणि पश्यन्तु मा कश्चिद् दुःखभाग्भवेत्॥',
             'en': 'May all be happy, may all be free from illness, may all see what is auspicious, may no one suffer.'},
            {'hi': 'ॐ पूर्णमदः पूर्णमिदं पूर्णात्पूर्णमुदच्यते।\nपूर्णस्य पूर्णमादाय पूर्णमेवावशिष्यते॥',
             'en': 'That is whole, this is whole; from the whole the whole arises. Take the whole from the whole, and the whole alone remains.'},
        ],
    },
}

# lead-in for the first verse and the pause after each, in seconds; the voice sets the rest of the timing
LEAD, GAP, OUTRO = 0.9, 1.0, 3.2
# a short should run 45-60 s of voice + pauses: between MIN_S and MAX_S the window of verses is as long as fits
MIN_S, MAX_S = 42.0, 58.0


def weekday_score(stotra, weekday):
    return float(stotra['days'].get(weekday, 0.0))


def unit_label(stotra, index):
    """Human label of verse `index` (0-based): 'Doha 1' for an opening doha, 'Chaupai 3' after them, 'Shloka 2'..."""
    first = stotra.get('first_units', 0)
    if index < first:
        return f'Doha {index + 1}'
    return f"{stotra['unit']} {index - first + 1}"


def unit_label_hi(stotra, index):
    first = stotra.get('first_units', 0)
    if index < first:
        return f'दोहा {index + 1}'
    return f"{stotra['unit_hi']} {index - first + 1}"


def range_label(stotra, start, end, hindi=False):
    """'Chaupai 1-4' (or 'Doha 1 - Chaupai 2' when the window crosses the opening dohas)."""
    f = unit_label_hi if hindi else unit_label
    a, b = f(stotra, start), f(stotra, end)
    if a.split()[0] == b.split()[0]:
        return f"{a}-{b.split()[-1]}"
    return f'{a} - {b}'
