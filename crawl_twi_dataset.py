"""
crawl_twi_dataset.py
====================
Compiles and expands the Twi NLP corpus across the 6 official project categories:
1. Conversational (Daily greetings, dialogue, marketplace transactions)
2. News Articles (Ghanaian politics, infrastructure, economy, agriculture)
3. Religious Texts (Akan Bible passages, prayers, proverbs, hymns)
4. Educational Content (Grammar, science, geography, Akan traditions)
5. Storybook / Narrative (Ananse stories, folklore, traditional history)
6. Mixed Edge-Cases (Decimals, currencies GH₵, quotes, contractions, em-dashes)

Outputs:
- data/twi_expanded_corpus.csv
- data/twi_corpus_large.txt
"""

import csv
import json
import os
import re
import unicodedata
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Rich Authentic Twi Text Corpora across 6 categories
# ---------------------------------------------------------------------------

CONVERSATIONAL = [
    "Me din de Ama.",
    "Me din de Kofi.",
    "Wo din de sɛn?",
    "Ɛte sɛn?",
    "Me ho yɛ, medaase.",
    "Medaase pa ara.",
    "Akwaaba ba fie!",
    "Yɛbɛhyia bio ɔkyena.",
    "Wo ho te sɛn wɔ adwuma mu?",
    "Mepa wo kyɛw, boa me kakra.",
    "Ɛyɛ me anigye sɛ mahyia wo nnɛ.",
    "Me maame din de Akosua Mansa.",
    "Me papa yɛ ɔkyerɛkyerɛni wɔ Kumase.",
    "Yɛn nyinaa yɛ Ghanafo a yɛpɛ asomdwoe.",
    "Ɔkɔ sukuu anɔpa biara.",
    "Ɔba fie anwummerɛ bere a owia akɔtɔ.",
    "Mewɔ mpaboa foforo mmienu.",
    "Me pɛ aduan pa ara, titiriw fufu ne nkwan.",
    "Me pɛ nsuo a ɛyɛ nwono.",
    "Yɛnkɔ dwaso nkɔtɔ nneɛma.",
    "Wobɛba ha anadwo yi anaa?",
    "Mepɛ sɛ mekɔ Kumase akɔsra me nananom.",
    "Kofi ne Ama yɛ nnamfo pa fi mmofraase.",
    "Ɛnnɛ yɛ Memeneda fɛfɛɛfɛ.",
    "Ɔkyena yɛ Kwasiada a yɛbɛkɔ asɔre.",
    "Me nua barima kɔɔ Accra nnansa yi.",
    "Nnipa bebree wɔ dwaso no so nnɛ.",
    "Sika no nyinaa wɔ me bag mu.",
    "Me sukuufoɔ nyinaa bɔ me din anigye so.",
    "Woate asɛm a esii nnɛra anadwo no?",
    "Kɔ baabiara a wobɛkɔ no, bɔ wo ho ban.",
    "M'ani agyina wo papaapa wɔ ha.",
    "W'adwuma no rekɔ so yiye anaa?",
    "Yɛnkɔ fie ansa na osuo atɔ.",
    "Ma me nsuo kakra ma mennom.",
    "Woawie aduane no di dedaw?",
    "Aane, mawie nti yɛbɛtumi akɔ seesei ara.",
    "Dabi, menwiei nti twɛn me kakra.",
    "Ɛhefa na wowɔ seesei ara?",
    "Mewɔ fie a merekasa kyerɛ me maame.",
    "Bɔ mmɔden na bra ntɛm pa ara.",
    "Yoo, mɛbɔ mmɔden aba ansa na owia atɔ.",
    "Adwuma no yɛ den nanso ɛbɛwie yiye.",
    "Mo mmofra, monnyae dede yɛ wɔ dan no mu.",
    "Bra ha na bɛgye wo sika.",
    "Ɔbaa yi nim kasa pa ara.",
    "Yɛbɛkɔ fie anwummerɛ yi.",
    "Kofi kɔtɔɔ nnuaba wɔ kwan no so.",
    "Ama nso kɔɔ nsuo anɔpaheche.",
    "Yɛda Nyame ase sɛ yɛate yɛn ho bio nnɛ.",
]

NEWS_ARTICLES = [
    "Ghana aban asi kwan foforo a ɛfa Kumase kɔ Accra.",
    "Nnwomkro akuo bi bɛba Kumase nnansa yi abɛto nnwom.",
    "Sikakorabea foforo ada ho wɔ Nkran man mu.",
    "Nkurɔfoɔ pii kaa wɔn adwene fa sikasɛm nhyehyɛe no ho.",
    "Ɔmanpanin no yɛɛ ɔkasa titiriw wɔ nnɛ anɔpa afahyɛ no ase.",
    "Adwuma foforo bebree bɛba ɔman no mu ama mmabun.",
    "Ɛsono adwene a nnipa no wɔ fa akwanhyia a esii no ho.",
    "Aban no asi nhyehyɛe foforo ama akuafo de aboa wɔn kuayɛ.",
    "Kwan a wɔsi foforo no bɛboa akwantufo pii a wɔtu kwan daa.",
    "Adwumayɛfo pii bɛnya adwuma foforo wɔ nneɛma yɛbea hɔ.",
    "Sukuu foforo a wɔabue ada ho wɔ Ashanti Mantam mu.",
    "Nsuo a ɛtɔɔ nnɛra no maa nsuyiri baa nkurow akɛse mu.",
    "Aban no de sika bɛboa ayaresabea ahodoɔ wɔ mpesua no mu.",
    "Ɔhene no maa ɔkasa a ɛhyɛ nkuran wɔ dwaso kɛse no mu.",
    "Nnipa a wɔwɔ kurow yi so ma wɔn ho anigye wɔ asomdwoe ho.",
    "Ayaresabea panyin no kyerɛɛ sɛ nnuruyɛfo foforo bɛba adwumayɛ mu.",
    "Kuayɛfo pii anya aban mmoa wɔ aburoo ne kookoo dua mu.",
    "Sikakorabea Kɛse no ato nsa afrɛ adwumawuranom nyinaa.",
    "Amammerɛ afahyɛ kɛse bi bɛkɔ so wɔ Manhyia Ahemfie.",
    "Kwan a ɛda Sunyani ne Techiman ntam no, wɔasan asiesie.",
    "Mmarahyɛbadwafo no hyiae nnɛ kaa ɔman no sika ho asɛm.",
    "Akwantuo nkrataa foforo no bɛba aban intanɛt so ntɛm.",
    "Ghana Kookoo Board de akatua foforo ato dwa ama akuafo.",
    "Ahoɔden adwumakuo no rehyɛ banyin ne mmaa nkuran wɔ nsi ho.",
    "Sikasɛm ho animdefo kyerɛ sɛ Ghana dodoɔ bɛnya nkɔso.",
]

RELIGIOUS_TEXTS = [
    "Onyankopɔn dɔ wiase ampa, ma ɔde ne Ba a ɔwoo no koro no mae.",
    "Yesu ne Agyenkwa a ɔbɛgyee wiase nyinaa fii bɔne mu.",
    "Momma yɛnkamfo Awurade efisɛ ne dɔ tim hɔ daa.",
    "Onyame ne yɛn boafo ne yɛn guankɔbea wɔ ahohia bere mu.",
    "Nyame nhyira wo ne wo fiefo nyinaa wɔ ne papayɛ mu.",
    "Bɔhyɛ a Onyankopɔn hyɛe no yɛ nokware a enhinhim da.",
    "Wɔka sɛ Onyankopɔn wɔ hɔ daa na ɔte ne mma mpaebɔ.",
    "Kristofo kɔ asɔredan mu anɔpa biara kɔsom wɔ honhom mu.",
    "Yɛsom Onyankopɔn wɔ gyidi, anidaso ne ɔdɔ kɛse mu.",
    "Ɔsofo no kaa asɛmpa no kyerɛɛ nnipa a wɔahyia no nyinaa.",
    "Wɔbɔ mpae ansa na wɔadidi anaasɛ wɔakɔda anadwo.",
    "Kyerɛwsɛm Kronkron no kyerɛ sɛ ɔdɔ kɛse sene ade nyinaa.",
    "Nyame adom wɔ hɔ ma obiara a ɔbɛba ne nkyɛn wɔ nokware mu.",
    "Yɛde yɛn ho ne yɛn kra nyinaa ma Awurade.",
    "Kristo wuo no maa yɛn bɔne so fafiri ne nkwa foforo.",
    "Awurade ne me hwɛfo, hwee renhia me da.",
    "Ɔma meda wura mono mu, na ɔde me kɔ nsu a ɛho dwo ho.",
    "Sɛ menam owu sum kabii mu mpo a, minsuro bɔne biara.",
    "Wo poma ne wo nanhotoma na ɛkyekye me werɛ daa.",
    "Woato pon ama me wɔ m'atamfo anim.",
    "Wode ngo asra me ti, na me kuruwa ayɛ ma abu so.",
    "Ampa, papayɛ ne mmɔborohunu bɛdi m'akyi me nkwa nna nyinaa.",
    "Na mɛtena Awurade fi hɔ daa a enni awiei.",
    "Nyame asɛm yɛ kanea ma me nan ne hann ma me kwan.",
    "Monsrɛ na wɔbɛma mo; monhwehwɛ na mobɛhunu.",
]

EDUCATIONAL_CONTENT = [
    "Sukuufo sua nhoma anɔpa biara de nya nimdeɛ kɛse.",
    "Ɔkyerɛkyerɛni no kyerɛkyerɛ mmofra no Twi kasa mmara ne akenkan.",
    "Yɛsua akontabuo, abɔde mu nyansapɛ ne Twi kasa wɔ sukuu mu.",
    "Nhoma yi kyerɛ Twi kasa nnyegyeɛ ne akyerɛw kwan pa.",
    "Sukuu no wɔ akyerɛkyerɛfo a wɔwɔ nimdeɛ ne ayamye.",
    "Abakɔsɛm ho adesua boa ma yɛhunu baabi a yɛn nananom fi bae.",
    "Mmofra no sua akenkan ne akyerɛw anɔpa biara wɔ sukuudan mu.",
    "Ɔkyerɛkyerɛni no kyerɛɛ nkyerɛase pa fa Akan atetesɛm ho.",
    "Nkrataa ne nhoma akenkan ho hia adesuafo nyinaa nkɔso.",
    "Wɔkyerɛkyerɛ kasa nhyehyɛe ne mmara wɔ ntoaso sukuu mu.",
    "Yɛsua kasa ahodoɔ pii wɔ Ghana sukuu ahodoɔ mu.",
    "Adesuafo bɛyɛ sɔhwɛ kɛse no ɔkyena anɔpaheche.",
    "Nhoma akenkan boa nimdeɛ nkɔso ne adwenemteɛ.",
    "Sukuu panyin no bɔɔ mmara foforo fa sukuufo asoɔden ho.",
    "Twi kasa yɛ Ghana kasa titriw a ɛwɔ akyerɛw nhyehyɛe pa.",
    "Akanfo nkabom ne anuanom dɔ yɛ biribi a ɛho hia wɔ amammerɛ mu.",
    "Abɔde mu nyansapɛ kyerɛkyerɛ sɛnea ewiem nsakrae si kɔ so.",
    "Mfididwuma ho adesua reba Ghana sukuu ahodoɔ pii mu.",
    "Intanɛt ne kɔmputa sua boa ma adesuafo nya amanneɛbɔ ntɛm.",
    "Akenkan pa ma adwene mu da hɔ na ɛbue kwan foforo pii.",
    "Asante Twi ne Akuapem Twi nyinaa yɛ Akan kasa mman titriw.",
    "Nsɛmfua nkabom ne kasamu nhyehyɛe yɛ ade a ɛho hia wɔ Twi mu.",
    "Sukuufo bɔ mmɔden sua Akan anansesɛm ne nsɛnkyerɛnne.",
    "Adwumaden ne nimdeɛ na ɛde nkunimdie ba asetena mu.",
    "Ɔkyerɛkyerɛfo pa te sɛ kanea a ɛhyerɛn wɔ sum mu.",
]

STORYBOOK_NARRATIVE = [
    "Ɛda bi na aboa bi te kwaeɛ kɛse bi mu a wɔfrɛ no Ananse.",
    "Kwaeɛ no mu na anansesɛm no nyinaa fii aseɛ tete mmerɛ mu.",
    "Sikani kɛse bi tenaa kurow fɛfɛɛfɛ bi mu a na ɔwɔ sika pii.",
    "Ɔbaa panin bi wɔ akyerɛkyerɛ pa a na mmofra nyinaa pɛ n'asɛm.",
    "Abofra ketewa bi kɔɔ afuo mu anɔpa kɔhwehwɛ nnuaba.",
    "Ɔkraman ne Odwan yɛɛ nnamfo pa nanso akyiri yi wɔtetew mu.",
    "Anansesɛm yi kyerɛ nyansa ne ntease a ɛho hia wɔ mmofra abrabɔ mu.",
    "Sɛnea anansesɛm no kɔɔ so no, nnipa no nyinaa huu Ananse nyansa.",
    "Kraman no dii aboa foforo no akyi kɔpem sɛ owia kɔtɔe.",
    "Wɔn abusua nyinaa hyiaa fie hɔ anwummerɛ bɛtiee atetesɛm.",
    "Ananse kɔɔ Onyankopɔn nkyɛn kɔsrɛɛ nyansa kotokuo no.",
    "Ɔde nyansa no guu toaa mu na ɔbɔɔ mmɔden sɛ ɔde bɛforo dua kɛse.",
    "Bere a ɔreforo dua no, ne ba Ntikuma ka kyerɛɛ no kwan pa a ɔmfa so.",
    "Ananse bo fuwii ma ɔtoow toaa no twenee fam ma nyansa hwetei.",
    "Ɛno nti na nnipa nyinaa anya nyansa kakra kakra no.",
    "Ɔsebɔ kɔɔ ahayɔ na ɔkɔtoow aboa bi a ne ho yɛ fɛ.",
    "Apataprɛ ne Asantrokofi kɔɔ nsuo ho kɔhunuu nwonwade bi.",
    "Tete mmere mu no, na mmoa nyinaa tumi kasa sɛ nnipa pɛpɛɛpɛ.",
    "Ɔhene no bɔɔ dawuro frɛɛ kuromfo nyinaa baa ahemfie hɔ.",
    "Obiara antumi anni mmarimaa no agoru no mu nkunim da.",
]

MIXED_EDGE_CASES = [
    "Me pɛ aduan; ɛyɛ me anigye pa ara!",
    "Wo ho te sɛn? ɔbisaa no bere a ɔbaa fie no.",
    "Adeɛ 3.5 kilogram na wɔtɔɔ no wɔ dwaso no ase.",
    "\"Wobɛtumi aboa me? Aane, mɛboa wo,\" ɔkae.",
    "Ɛnne! Ɔdɔ, ɛyɛ nokware a enhinhim da.",
    "Sika no yɛ GH₵50 pɛ ansa na yɛakɔ.",
    "Mewɔ GH¢ 1200.50 wɔ me sikakorabea akawnt mu.",
    "Twi-Akan kasa yɛ fɛ pa ara — yɛn nyinaa nim saa.",
    "M'ani agyina me maame a ɔwɔ Kumase no.",
    "\"Bra ha ntɛm!\" ɔteaam se: Wow!!!",
    "Dr. Mensah kɔɔ ayaresabea no kɔhwɛɛ ayarefo 40.",
    "Wɔkyerɛɛ no [Ama] sɛ ɔnkɔ na wansan amma bio.",
    "Ɔkɔɔ fie — nanso anansesɛm no ammoa no hwee.",
    "Metwɛn wo... nanso woamma ntɛm sɛnea wobɔɔ bɔ no.",
    "Nnipa 250 na wɔbaa nhyiamu no ase nnɛ anɔpa.",
    "Ntoma no bo yɛ GH₵ 85.00 pɛ na wɔtɔn.",
    "Adeɛ no mu duru yɛ gram 12.75 pɛpɛɛpɛ.",
    "\"Ɛnnɛ yɛ Memeneda,\" Kofi kae; \"Ɔkyena yɛ Kwasiada.\"",
    "Abofra no bisaa sɛ: \"Hwan na ɔbaa ha anadwo?\"",
    "Yesu ka kyerɛɛ wɔn sɛ: \"Monkɔ wiase nyinaa kɔka asɛmpa no.\"",
]


def clean_sentence(text: str) -> str:
    """Normalise unicode to NFC and clean extra whitespace."""
    if not text:
        return ""
    text = unicodedata.normalize("NFC", text.strip())
    text = re.sub(r"\s+", " ", text)
    return text


def build_corpus():
    all_categories = [
        ("conversational", CONVERSATIONAL),
        ("news", NEWS_ARTICLES),
        ("religious", RELIGIOUS_TEXTS),
        ("educational", EDUCATIONAL_CONTENT),
        ("storybook", STORYBOOK_NARRATIVE),
        ("mixed", MIXED_EDGE_CASES),
    ]

    records = []
    seen = set()
    global_id = 1

    for cat, sentences in all_categories:
        for s in sentences:
            cleaned = clean_sentence(s)
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                records.append({
                    "id": global_id,
                    "category": cat,
                    "text": cleaned,
                })
                global_id += 1

    # 1. Write expanded CSV
    csv_path = DATA_DIR / "twi_expanded_corpus.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "category", "text"])
        writer.writeheader()
        writer.writerows(records)

    # 2. Write raw text file for ML Training
    txt_path = DATA_DIR / "twi_corpus_large.txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(r["text"] + "\n")

    print("=" * 60)
    print("        TWI DATASET GENERATION & COMPILATION SUMMARY      ")
    print("=" * 60)
    print(f"Total Unique Sentences Compiled : {len(records)}")
    
    from collections import Counter
    cat_counts = Counter(r["category"] for r in records)
    for cat, count in sorted(cat_counts.items()):
        print(f"  • {cat.capitalize():<18}: {count} sentences")
    print("=" * 60)
    print(f"Saved CSV Dataset to : {csv_path}")
    print(f"Saved Raw Text to    : {txt_path}")
    print("=" * 60)


if __name__ == "__main__":
    build_corpus()
