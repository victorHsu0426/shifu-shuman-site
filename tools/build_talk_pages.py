# -*- coding: utf-8 -*-
"""建立「一支影片一頁」的單集頁。

資料來源：
  dharma-ask.json   標題、時長、章節時間碼
  _talk_cache/*.json YouTube 上傳的 zh-Hant 字幕（tools/fetch_talk_transcript.py）
  _kb/chunks.json    舊課程逐字稿（md 原始檔在 E:\誌麟\見額法師\arcrun知識庫）
  META               人工撰寫的摘要、重點、延伸連結

用法：python tools/build_talk_pages.py
輸出：talks/<youtube-id>.html
"""
import html
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gtm import ensure_gtm  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'talks')
CACHE = os.path.join(ROOT, '_talk_cache')
SITE = 'https://shifu-shuman.org/'

META = {
    # ---------- 不在乎不要怕 ----------
    'FHAU5TBOLxo': {
        'series': '不在乎不要怕', 'ep': '第 4 堂',
        'title': '以正念面對生命的流轉無常',
        'upload': '2025-02-22', 'dur': '1 小時 26 分', 'iso': 'PT1H26M7S',
        'desc': '見額法師談無常：讓我們苦的不是無常，而是執取。從 74 歲老人的故事，談如何用正念面對老病死，把每一天活成當下。',
        'lead': '這一堂從一位 74 歲長者的故事說起：他承認色身會老，卻不讓身體限制自己想做的事。法師指出，讓我們痛苦的不是無常本身，而是心裡的執取與貪愛；變動，才是世間不變的真理。',
        'points': [
            '無常不是意外，而是老、病、死的日常。',
            '苦的來源不是無常，是我們對它的執取與放不下。',
            '生命力，在遠離顛倒夢想的地方。',
            '「從生到死有多遠？」把話說清楚，把心放回當下。',
        ],
        'md': '4_不在乎不要怕_以正念面對生命的流轉無常_(見額法師_講授).md',
        'related': [
            ('文章', '一想到死亡就害怕，怎麼辦？', '../articles/death.html'),
            ('文章', '親人過世，走不出來，怎麼辦？', '../articles/grief.html'),
            ('法語問心', '無常、生死相關開示', '../ask.html?q=' + quote('面對無常與死亡')),
            ('同系列', '把自己活成一道智慧光', '8zmfVFPv6X0.html'),
        ],
    },
    '8zmfVFPv6X0': {
        'series': '不在乎不要怕', 'ep': '第 8 堂',
        'title': '把自己活成一道智慧光',
        'upload': '2025-03-25', 'dur': '1 小時 30 分', 'iso': 'PT1H30M35S',
        'desc': '不在乎不要怕最終堂：從「一個兒子、兩個媳婦」到異地求學、捷運上的觀察，談如何把自己活成一道光，在虛空裡沒有障礙。',
        'lead': '最後一堂課談人際關係。從「一個兒子、兩個媳婦」的家庭磨合，到法師自己在國外求學的適應，再到捷運車廂裡「眼中塞滿虛空」的觀察，談如何把自己活成一道光——能接納一切，也能照亮別人。',
        'points': [
            '家庭裡的和解，往往從「先看見對方的辛苦」開始。',
            '異地適應不是把自己變硬，而是學會安住。',
            '人與人之間最遠的距離，是各自看著手機。',
            '「不在乎、不要怕」不是口號，要一次一次練。',
        ],
        'md': '8_把自己活成一道智慧光_(見額法師_講授).md',
        'related': [
            ('文章', '和家人講沒幾句就吵架，怎麼辦？', '../articles/family.html'),
            ('文章', '被批評、被貼標籤，怎麼才不在意？', '../articles/criticism.html'),
            ('法語問心', '人際關係相關開示', '../ask.html?q=' + quote('人際關係 委屈')),
            ('同系列', '以正念面對生命的流轉無常', 'FHAU5TBOLxo.html'),
        ],
    },

    # ---------- 法華經全景 ----------
    'G_KniQ7W1Eg': {
        'series': '法華經全景', 'ep': '第 1 集',
        'title': '法華經簡介與一佛乘思想',
        'upload': '2026-08-05', 'dur': '1 小時 24 分', 'iso': 'PT1H24M11S',
        'desc': '《法華經》導讀：經中之王、圓教實相、大悲願、成佛法門四大特色，以及「眾生皆當作佛」的一佛乘思想。',
        'lead': '這一集是整部《法華經》的導讀。法師先談《法華經》的四個特色——經中之王、圓教實相、大悲願、成佛法門，再以《華嚴》與《法華》對照：讀《華嚴》看見佛的富貴，讀《法華》看見自己本具的富貴。全經的核心，就是「眾生皆當作佛」。',
        'points': [
            '《法華經》四大特色：經中之王、圓教實相、大悲願、成佛法門。',
            '《華嚴》見佛之富貴，《法華》見自身之富貴。',
            '一佛乘：聲聞、緣覺、菩薩，最終都歸向佛道。',
            '佛不捨一眾生：散亂心、增上慢、惡人、女眾、畜生，皆得受記。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 2 集：一至六品綱要與修行實踐', 'AiitEyC8L5g.html'),
            ('同系列', '第 3 集：七至二十一品綱要與修行實踐', 'rqFXrC721N4.html'),
            ('法語問心', '法華經相關開示', '../ask.html?q=' + quote('法華經 一佛乘')),
        ],
        'next': 'AiitEyC8L5g',
    },
    'AiitEyC8L5g': {
        'series': '法華經全景', 'ep': '第 2 集',
        'title': '一至六品綱要與修行實踐',
        'upload': '2026-09-04', 'dur': '1 小時 31 分', 'iso': 'PT1H31M25S',
        'desc': '《法華經》一至六品：序品放光、方便品開示悟入、譬喻品火宅三車、信解品窮子喻、藥草喻一雨普潤、授記品受記作佛。',
        'lead': '第二集先把全經骨架搭起來：三種漢譯本、智者大師判「迹門」與「本門」，再逐品講一至六品。每一品都配一個可以帶回家的功課，讓經文不只讀過，還能練習。',
        'points': [
            '鳩摩羅什譯本原為二十七品，後加入〈提婆達多品〉成為二十八品。',
            '智者大師把全經分為「迹門」與「本門」兩大部分。',
            '〈序品〉眉間放光，預示開顯；功課是「靜心觀察」。',
            '〈方便品〉開示悟入佛之知見；功課是「破執顯真」。',
            '〈譬喻品〉火宅三車與大白牛車；〈信解品〉窮子喻；〈藥草喻品〉一雨普潤；〈授記品〉四大聲聞受記。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 1 集：法華經簡介與一佛乘思想', 'G_KniQ7W1Eg.html'),
            ('同系列', '第 3 集：七至二十一品綱要與修行實踐', 'rqFXrC721N4.html'),
            ('法語問心', '法華經相關開示', '../ask.html?q=' + quote('法華經 譬喻')),
        ],
        'prev': 'G_KniQ7W1Eg', 'next': 'rqFXrC721N4',
    },
    'rqFXrC721N4': {
        'series': '法華經全景', 'ep': '第 3 集',
        'title': '七至二十一品綱要與修行實踐',
        'upload': '2026-09-21', 'dur': '1 小時 36 分', 'iso': 'PT1H36M11S',
        'desc': '《法華經》七至二十一品：化城喻、衣珠喻、五種法師行、見寶塔、提婆達多、四安樂行與如來壽量。',
        'lead': '第三集從〈化城喻品〉走到第二十一品。化城是方便，休息可以，但不能得少為足；衣珠喻說人人本有寶珠卻不自知；〈法師品〉談五種法師行與弘經三軌；〈提婆達多品〉則說惡人與女身皆能成佛。',
        'points': [
            '〈化城喻品〉：化城是方便施設，可以休息，但不能停在那裡。',
            '〈五百弟子受記品〉衣珠喻：寶珠一直在衣裡，要內觀才會發現。',
            '〈法師品〉：受持、讀、誦、解說、書寫，是五種法師行；弘經三軌為慈悲、忍辱、空觀。',
            '〈見寶塔品〉：多寶佛塔現前，古今諸佛同證。',
            '〈提婆達多品〉：逆增上緣，怨親平等；惡人與女身皆得成佛。',
            '〈安樂行品〉：四安樂行，是弘經者的護身符。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 1 集：法華經簡介與一佛乘思想', 'G_KniQ7W1Eg.html'),
            ('同系列', '第 2 集：一至六品綱要與修行實踐', 'AiitEyC8L5g.html'),
            ('法語問心', '法華經相關開示', '../ask.html?q=' + quote('法華經 安樂行')),
        ],
        'prev': 'AiitEyC8L5g', 'next': 'jC1Mtzdl2Ew',
    },
    'jC1Mtzdl2Ew': {
        'series': '法華經全景', 'ep': '第 4 集',
        'title': '二十二至二十八品綱要與修行實踐',
        'upload': '2026-09-30', 'dur': '53 分', 'iso': 'PT53M30S',
        'desc': '《法華經》二十二至二十八品：囑累品的付囑、藥王菩薩捨身求法、普門品的尋聲救苦、普賢勸發品的得經四法。',
        'lead': '第四集收尾：〈囑累品〉世尊三度摩頂，把《法華經》交到後來的人手上；〈藥王菩薩本事品〉談捨身求法與法布施；〈普門品〉則把觀音菩薩尋聲救苦的願，交回我們手上——發願做菩薩的人間手眼。',
        'points': [
            '〈囑累品〉：三度摩頂付囑，重點在「如說修行」與世代傳承。',
            '〈藥王菩薩本事品〉：燃身供佛表最高敬意，真正的法供養是依法修行。',
            '〈妙音菩薩品〉：普現色身三昧，依眾生根機善巧應化。',
            '〈普門品〉：救七難、解三毒、滿二求；發願做菩薩的人間手眼。',
            '〈陀羅尼品〉與〈妙莊嚴王本事品〉：護持弘法，善巧度化剛強眷屬。',
            '〈普賢菩薩勸發品〉：得經四法，實踐普賢十大願。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 3 集：七至二十一品綱要與修行實踐', 'rqFXrC721N4.html'),
            ('同系列', '第 5 集：讀經方法與序品第一導讀', 'VK5ax3LsI8c.html'),
            ('法語問心', '觀世音菩薩相關開示', '../ask.html?q=' + quote('觀世音菩薩 普門品')),
        ],
        'prev': 'rqFXrC721N4', 'next': 'VK5ax3LsI8c',
    },
    'VK5ax3LsI8c': {
        'series': '法華經全景', 'ep': '第 5 集',
        'title': '讀經方法與序品第一導讀',
        'upload': '2026-10-05', 'dur': '56 分', 'iso': 'PT56M10S',
        'desc': '怎麼讀一部經？5W1H、經首六事成就、祖師五法，再進〈序品〉：靈山法會、天雨四華與白毫相光。',
        'lead': '第五集回到「怎麼讀經」。法師先給工具——5W1H、經首六事成就、祖師五法（消文、釋義、顯理、舉證、勸修），再進〈序品〉：靈山法會、天雨四華、破闇的白毫相光。讀懂瑞相，才知道佛陀為什麼放光。',
        'points': [
            '讀經工具：5W1H，達到「讀誦通利、正憶念」。',
            '經首「六事成就」，是判定經典的格式。',
            '祖師五法：消文、釋義、顯理、舉證、勸修。',
            '〈序品〉：靈山法會、天雨四華、白毫相光。',
            '日常反思三問：體恤他人深層之苦、放下所知障、定心應變。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 4 集：二十二至二十八品綱要與修行實踐', 'jC1Mtzdl2Ew.html'),
            ('同系列', '第 6 集：方便品第二：諸法實相與十如是', 'Fkp7mfuTQr0.html'),
            ('法語問心', '讀經方法相關開示', '../ask.html?q=' + quote('讀經 方法 經典')),
        ],
        'prev': 'jC1Mtzdl2Ew', 'next': 'Fkp7mfuTQr0',
    },
    'Fkp7mfuTQr0': {
        'series': '法華經全景', 'ep': '第 6 集',
        'title': '方便品第二：諸法實相與十如是',
        'upload': '2026-10-08', 'dur': '1 小時 43 分', 'iso': 'PT1H43M56S',
        'desc': '〈方便品〉：正直捨方便、五千增上慢人退席、開示悟入佛之知見，以及以「揉麵團」剖析十如是。',
        'lead': '第六集進入〈方便品〉——全經最核心的一品。從「正直捨方便」、舍利弗三請、五千增上慢人退席，到「開示悟入佛之知見」，再到十如是。法師用「揉麵團」剖析十如是，讓實相不只是名相。',
        'points': [
            '正直捨方便：權巧是工具，究竟是一佛乘。',
            '舍利弗三請，五千增上慢人退席；學法要有空杯心態。',
            '隨他意說與隨自意說。',
            '三世諸佛皆為一佛乘；散亂心供養、稱佛名亦可成佛道。',
            '一大事因緣：開示悟入佛之知見。',
            '十如是：以揉麵團為喻，實修破除我執偏見。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 5 集：讀經方法與序品第一導讀', 'VK5ax3LsI8c.html'),
            ('同系列', '第 7 集：第三至五品：法華三喻開顯一乘', 'OeARgYTQNsw.html'),
            ('法語問心', '諸法實相相關開示', '../ask.html?q=' + quote('諸法實相 十如是')),
        ],
        'prev': 'VK5ax3LsI8c', 'next': 'OeARgYTQNsw',
    },
    'OeARgYTQNsw': {
        'series': '法華經全景', 'ep': '第 7 集',
        'title': '第三至五品：法華三喻開顯一乘',
        'upload': '2026-10-16', 'dur': '1 小時 41 分', 'iso': 'PT1H41M55S',
        'desc': '火宅喻、窮子喻、藥草喻：三界無安猶如火宅，三車是方便，大白牛車是真實；一雨普潤，三草二木各得生長。',
        'lead': '第七集講「法華三喻」：火宅喻、窮子喻、藥草喻。三界無安，猶如火宅；長者設三車，最後等賜大白牛車。窮子除糞二十年，才敢承擔家業。藥草喻則是一雨普潤，三草二木各得生長。',
        'points': [
            '〈譬喻品〉：舍利弗蒙佛授記；三界無安，猶如火宅。',
            '火宅喻：三車是善巧，等賜大白牛車才是真實。',
            '〈信解品〉：窮子喻，除糞二十年，從不敢相認到承擔家業。',
            '〈藥草喻品〉：一雨普潤，三草二木各得生長。',
            '修行反思：檢視自己深陷的火宅，也學會引導眾生。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 6 集：方便品第二：諸法實相與十如是', 'Fkp7mfuTQr0.html'),
            ('同系列', '第 8 集：第六至九品：化城喻與衣珠喻', 'KyKR_UDy7MY.html'),
            ('法語問心', '火宅、三界相關開示', '../ask.html?q=' + quote('三界火宅 出離')),
        ],
        'prev': 'Fkp7mfuTQr0', 'next': 'KyKR_UDy7MY',
    },
    'KyKR_UDy7MY': {
        'series': '法華經全景', 'ep': '第 8 集',
        'title': '第六至九品：化城喻與衣珠喻',
        'upload': '2026-10-14', 'dur': '1 小時 48 分', 'iso': 'PT1H48M44S',
        'desc': '授記品、化城喻、衣珠喻：授記不是恩賜；化城只是中途休息；寶珠一直在你衣裡。',
        'lead': '第八集談授記與兩個譬喻。四大聲聞受記，淨土之相現前；師資相應，授記不是恩賜。化城喻裡，大通智勝佛與十六王子的因緣跨越三千塵點劫；化城只是中途休息，寶所才是目的。衣珠喻則說：寶珠一直在你衣裡。',
        'points': [
            '〈授記品〉：四大聲聞受記；心淨則國土淨。',
            '化城喻：大通智勝佛與十六王子，三千塵點劫的法緣。',
            '化城是方便止息，不能得少為足。',
            '衣珠喻：寶珠本在衣裡，要內觀才會發現。',
            '內祕菩薩行，外現是聲聞：阿難、羅睺羅亦得受記。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 7 集：第三至五品：法華三喻開顯一乘', 'OeARgYTQNsw.html'),
            ('同系列', '第 9 集：第十至十五品：弘經三軌與四安樂行', 'N5JdwazRKYQ.html'),
            ('法語問心', '成佛、授記相關開示', '../ask.html?q=' + quote('成佛 授記')),
        ],
        'prev': 'OeARgYTQNsw', 'next': 'N5JdwazRKYQ',
    },
    'N5JdwazRKYQ': {
        'series': '法華經全景', 'ep': '第 9 集',
        'title': '第十至十五品：弘經三軌與四安樂行',
        'upload': '2026-10-20', 'dur': '1 小時 58 分', 'iso': 'PT1H58M46S',
        'desc': '法師品五種法師行與弘經三軌、見寶塔品二佛並坐、提婆達多品惡人與龍女成佛、安樂行品四安樂行。',
        'lead': '第九集談「誰能弘經」。〈法師品〉定義五種法師，立誓做如來使；弘經三軌是慈悲、忍辱、空觀。〈見寶塔品〉多寶佛塔湧現，二佛並坐。〈提婆達多品〉說惡人成佛、龍女即身成佛。〈安樂行品〉給出四安樂行與髻珠喻。',
        'points': [
            '五種法師：受持、讀、誦、解說、書寫；立誓承擔如來使。',
            '弘經三軌：慈悲、忍辱、空觀。',
            '〈見寶塔品〉：多寶佛塔湧現，二佛並坐，古今同證。',
            '〈提婆達多品〉：惡人成佛、龍女即身成佛，破除女身五障。',
            '〈安樂行品〉：四安樂行與髻珠喻。',
            '〈從地湧出品〉：打破線性時空，發掘本具如來智。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 8 集：第六至九品：化城喻與衣珠喻', 'KyKR_UDy7MY.html'),
            ('同系列', '第 10 集：第十六至二十品：如來法身常住', 'B69Rp25Dw9Y.html'),
            ('法語問心', '弘法、忍辱相關開示', '../ask.html?q=' + quote('弘法 忍辱')),
        ],
        'prev': 'KyKR_UDy7MY', 'next': 'B69Rp25Dw9Y',
    },
    'B69Rp25Dw9Y': {
        'series': '法華經全景', 'ep': '第 10 集',
        'title': '第十六至二十品：如來法身常住與持經功德',
        'upload': '2026-10-23', 'dur': '1 小時 58 分', 'iso': 'PT1H58M3S',
        'desc': '如來壽量品的良醫喻、分別功德品一念信解、隨喜功德品、法師功德品六根清淨、常不輕菩薩品。',
        'lead': '第十集進入「本門」。〈如來壽量品〉以良醫喻說明：佛示現滅度，是為了破除眾生的懈怠；佛是永恆的覺者。〈分別功德品〉談一念信解，〈隨喜功德品〉談轉教第五十人的功德，〈法師功德品〉談六根清淨，〈常不輕菩薩品〉談「不敢輕慢」。',
        'points': [
            '良醫喻：佛示現滅度，為破眾生懈怠。',
            '如來壽量：佛超越時間，常住法身。',
            '為實施權、開權顯實。',
            '一念信解與隨喜功德：轉教第五十人亦不可思議。',
            '〈法師功德品〉：精進弘經，現世六根清淨。',
            '〈常不輕菩薩品〉：不敢輕慢一切眾生。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 9 集：第十至十五品：弘經三軌與四安樂行', 'N5JdwazRKYQ.html'),
            ('同系列', '第 11 集：第二十至二十四品：佛法傳承與報佛深恩', 'qKgGzFuFRro.html'),
            ('法語問心', '法身、功德相關開示', '../ask.html?q=' + quote('法身 功德')),
        ],
        'prev': 'N5JdwazRKYQ', 'next': 'qKgGzFuFRro',
    },
    'qKgGzFuFRro': {
        'series': '法華經全景', 'ep': '第 11 集',
        'title': '第二十至二十四品：佛法傳承與報佛深恩',
        'upload': '2026-10-29', 'dur': '1 小時 53 分', 'iso': 'PT1H53M46S',
        'desc': '如來神力品的放光、囑累品三度摩頂、藥王菩薩燃身供佛、妙音菩薩三十四應化身。',
        'lead': '第十一集從常不輕菩薩的行持接下去：〈如來神力品〉出廣長舌相、毛孔放光；〈囑累品〉世尊三度摩頂，把經付囑地湧菩薩。〈藥王菩薩本事品〉談燃身供佛與第一法供養；〈妙音菩薩品〉談三十四應化身，莫輕彼國生下劣想。',
        'points': [
            '常不輕菩薩：一切眾生皆當作佛，故不敢輕慢。',
            '〈如來神力品〉：廣長舌相、毛孔放光，表徵誠實與加持。',
            '〈囑累品〉：三度摩頂，付囑地湧菩薩。',
            '〈藥王菩薩本事品〉：燃身供佛，為法忘軀；第一法供養是依法修行。',
            '〈妙音菩薩品〉：三十四應化身，莫輕彼國生下劣想。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 10 集：第十六至二十品：如來法身常住', 'B69Rp25Dw9Y.html'),
            ('同系列', '第 12 集：第二十五至二十八品：菩薩慈悲示現度眾', 'dF-0IOorces.html'),
            ('法語問心', '供養、精進相關開示', '../ask.html?q=' + quote('法供養 精進')),
        ],
        'prev': 'B69Rp25Dw9Y', 'next': 'dF-0IOorces',
    },
    'dF-0IOorces': {
        'series': '法華經全景', 'ep': '第 12 集',
        'title': '第二十五至二十八品：菩薩慈悲示現度眾與行願圓滿',
        'upload': '2026-11-03', 'dur': '1 小時 27 分', 'iso': 'PT1H27M25S',
        'desc': '普門品的觀世音、陀羅尼品的神咒護持、妙莊嚴王本事品的善巧度化、普賢勸發品的得經四法。',
        'lead': '最後一集講〈普門品〉與圓滿。觀世音菩薩尋聲救苦：救七難、解三毒、滿二求，三十三應化身。〈陀羅尼品〉談神咒護持；〈妙莊嚴王本事品〉談善巧度化邪見眷屬，轉家庭為道場；〈普賢菩薩勸發品〉談末世得經四法。',
        'points': [
            '觀世音名號：靜觀慈聞，尋聲救苦。',
            '救七難、解三毒、滿二求；三十三應化身。',
            '施無畏者：幫眾生克服內心的貪瞋癡風浪。',
            '〈陀羅尼品〉：神咒總持，護持弘法者。',
            '〈妙莊嚴王本事品〉：善巧度化邪見眷屬，轉家庭為道場。',
            '〈普賢菩薩勸發品〉：得經四法，行滿願圓。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 11 集：第二十至二十四品：佛法傳承與報佛深恩', 'qKgGzFuFRro.html'),
            ('法語問心', '觀世音菩薩相關開示', '../ask.html?q=' + quote('觀世音菩薩 普門品')),
            ('佛法覺音', '回到佛法覺音總覽', '../dharma-talks.html'),
        ],
        'prev': 'qKgGzFuFRro',
    },

    # ---------- 天台宗五時八教 ----------
    'elxsPIknoR8': {
        'series': '天台宗五時八教', 'ep': '第 1 集',
        'title': '天台宗五時八教要義（第 1 集）',
        'page_title': '第 1 集：學佛與佛學、佛陀出世的本懷｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-03', 'dur': '1 小時 30 分', 'iso': 'PT1H30M43S',
        'desc': '天台宗五時八教第一集：學佛與佛學的差別、佛陀出世的本懷、研經的工具與整門課的大綱。',
        'lead': '第一集先談「為什麼要學天台」。從學佛與佛學的差別、佛陀出世的本懷，到研讀經典的工具與整門課的大綱，先把方向定清楚，再進五時八教。',
        'points': [
            '學佛是實踐，佛學是研究，兩者要並行。',
            '佛陀出世的本懷，是開示悟入佛之知見。',
            '研經需要工具與方法，不是憑感覺讀。',
            '先看大綱，才知道五時八教在整體中的位置。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 2 集：根機、八教總說與智顗大師', 'inhcEkU9R4M.html'),
            ('法語問心', '學佛、初心相關開示', '../ask.html?q=' + quote('學佛 初心')),
            ('佛法覺音', '回到佛法覺音總覽', '../dharma-talks.html'),
        ],
        'next': 'inhcEkU9R4M',
    },
    'inhcEkU9R4M': {
        'series': '天台宗五時八教', 'ep': '第 2 集',
        'title': '天台宗五時八教要義（第 2 集）',
        'page_title': '第 2 集：根機、八教總說與智顗大師｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-07', 'dur': '1 小時 45 分', 'iso': 'PT1H45M56S',
        'desc': '天台宗五時八教第二集：眾生根機、化儀四教與化法四教的分類，以及智顗大師的生平、修行悟道與著述。',
        'lead': '第二集建立骨架：眾生根機不同，所以佛說法有「化儀」與「化法」兩類八教；再介紹智者大師的生平、修行悟道與著述，讓理論有血有肉。',
        'points': [
            '根機有利鈍，法門有頓漸。',
            '八教分「化儀四教」（頓、漸、祕密、不定）與「化法四教」（藏、通、別、圓）。',
            '學五時八教的正確心態：不是分類癖，是為了判別藥方。',
            '智顗大師的生平、修行悟道與著述。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 1 集：學佛與佛學、佛陀出世的本懷', 'elxsPIknoR8.html'),
            ('同系列', '第 3 集：天台教學特色與五時（上）', 'Rv0GN6NIbnI.html'),
            ('法語問心', '根機、契機相關開示', '../ask.html?q=' + quote('根機 契機')),
        ],
        'prev': 'elxsPIknoR8', 'next': 'Rv0GN6NIbnI',
    },
    'Rv0GN6NIbnI': {
        'series': '天台宗五時八教', 'ep': '第 3 集',
        'title': '天台宗五時八教要義（第 3 集）',
        'page_title': '第 3 集：天台教學特色與五時（上）｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-14', 'dur': '1 小時 43 分', 'iso': 'PT1H43M0S',
        'desc': '天台宗五時八教第三集：智顗大師的止觀著作、天台教學特色，以及五時中的華嚴時、鹿苑時、方等時。',
        'lead': '第三集先談智者大師的止觀著作與天台教學特色，再進「五時」的前三時：華嚴時、鹿苑時（阿含）、方等時。五時不是時間表，而是佛陀教化的次第。',
        'points': [
            '智者大師的止觀著作，是天台實踐的根基。',
            '天台教學特色：教觀雙美，判教與實修並重。',
            '華嚴時：佛成道後先說大法，眾生卻聽不懂。',
            '鹿苑時（阿含）：先說四諦，讓眾生有基礎。',
            '方等時：彈偏斥小，引向大乘。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 2 集：根機、八教總說與智顗大師', 'inhcEkU9R4M.html'),
            ('同系列', '第 4 集：般若時、法華涅槃時與五時譬喻', 'X6LyKOhq1c0.html'),
            ('法語問心', '止觀、禪修相關開示', '../ask.html?q=' + quote('止觀 禪修')),
        ],
        'prev': 'inhcEkU9R4M', 'next': 'X6LyKOhq1c0',
    },
    'X6LyKOhq1c0': {
        'series': '天台宗五時八教', 'ep': '第 4 集',
        'title': '天台宗五時八教要義（第 4 集）',
        'page_title': '第 4 集：般若時、法華涅槃時與五時譬喻｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-21', 'dur': '1 小時 41 分', 'iso': 'PT1H41M13S',
        'desc': '天台宗五時八教第四集：般若時與法華涅槃時、通時的五時，以及乳酪生酥熟酥醍醐的五時譬喻。',
        'lead': '第四集補齊五時的後二時：般若時與法華涅槃時；再談「通時」——五時不只按時間，也可通於一念，最後用譬喻把五時串起來。',
        'points': [
            '般若時：說空破執，為法華鋪路。',
            '法華涅槃時：開權顯實，會三歸一。',
            '「通時」：五時不只按時間，也通於一心的修證。',
            '五時譬喻：乳、酪、生酥、熟酥、醍醐。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 3 集：天台教學特色與五時（上）', 'Rv0GN6NIbnI.html'),
            ('同系列', '第 5 集：化儀四教與三教相', 'uF2KilLJuvc.html'),
            ('法語問心', '般若、空性相關開示', '../ask.html?q=' + quote('般若 空性')),
        ],
        'prev': 'Rv0GN6NIbnI', 'next': 'uF2KilLJuvc',
    },
    'uF2KilLJuvc': {
        'series': '天台宗五時八教', 'ep': '第 5 集',
        'title': '天台宗五時八教要義（第 5 集）',
        'page_title': '第 5 集：化儀四教與三教相｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-24', 'dur': '1 小時 41 分', 'iso': 'PT1H41M17S',
        'desc': '天台宗五時八教第五集：化儀四教（頓、漸、祕密、不定），以及三教相的教門與觀門。',
        'lead': '第五集講「化儀四教」：頓、漸、祕密、不定——這是佛陀教化眾生的方式；再談三教相的「教門」與「觀門」，把判教從名相帶回觀行。',
        'points': [
            '化儀四教談的是「怎麼教」，不是「教什麼」。',
            '頓教直說大法，漸教次第引導。',
            '祕密教與不定教：同席聞法，各自得益不同。',
            '三教相：教門與觀門，判教要能回到自己的修行。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 4 集：般若時、法華涅槃時與五時譬喻', 'X6LyKOhq1c0.html'),
            ('同系列', '第 6 集：化法四教（上）：藏教與通教', 'dJpr4ct1BjA.html'),
            ('法語問心', '觀行、修行方法相關開示', '../ask.html?q=' + quote('觀行 修行方法')),
        ],
        'prev': 'X6LyKOhq1c0', 'next': 'dJpr4ct1BjA',
    },
    'dJpr4ct1BjA': {
        'series': '天台宗五時八教', 'ep': '第 6 集',
        'title': '天台宗五時八教要義（第 6 集）',
        'page_title': '第 6 集：化法四教（上）：藏教與通教｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-28', 'dur': '1 小時 37 分', 'iso': 'PT1H37M40S',
        'desc': '天台宗五時八教第六集：釋疑與禪宗密意，化法四教的藏教與通教，析空觀與體空觀。',
        'lead': '第六集先解答學員的疑問，並談禪宗的密意，再進「化法四教」：藏教與通教。化法四教談的是「教什麼」，四教的分野在於對空性的體會。',
        'points': [
            '釋疑：把前面的問題釐清，才能繼續往前。',
            '禪宗的密意：不立文字，不離文字。',
            '藏教：說生滅四諦，修析空觀。',
            '通教：說無生四諦，修體空觀，通前通後。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 5 集：化儀四教與三教相', 'uF2KilLJuvc.html'),
            ('同系列', '第 7 集：化法四教（下）：別教與圓教', 'HTstIxhZPNI.html'),
            ('法語問心', '空觀、四諦相關開示', '../ask.html?q=' + quote('空觀 四聖諦')),
        ],
        'prev': 'uF2KilLJuvc', 'next': 'HTstIxhZPNI',
    },
    'HTstIxhZPNI': {
        'series': '天台宗五時八教', 'ep': '第 7 集',
        'title': '天台宗五時八教要義（第 7 集）',
        'page_title': '第 7 集：化法四教（下）：別教與圓教｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-10-31', 'dur': '1 小時 52 分', 'iso': 'PT1H52M12S',
        'desc': '天台宗五時八教第七集：化法四教的別教與圓教，次第三觀與一心三觀，煩惱即菩提。',
        'lead': '第七集講化法四教的後二教：別教與圓教。別教次第修證，圓教圓融無礙；差別在於能不能「即」——煩惱即菩提、生死即涅槃。',
        'points': [
            '別教：次第三觀，歷別而修。',
            '圓教：一心三觀，圓融相即。',
            '圓教的「即」：不是把煩惱變成菩提，是當下體會。',
            '四教不是四個宗派，是四種根機與教法。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 6 集：化法四教（上）：藏教與通教', 'dJpr4ct1BjA.html'),
            ('同系列', '第 8 集：化法四教的對照（一）', 'ylCrVlNRb4g.html'),
            ('法語問心', '一心三觀相關開示', '../ask.html?q=' + quote('一心三觀 圓教')),
        ],
        'prev': 'dJpr4ct1BjA', 'next': 'ylCrVlNRb4g',
    },
    'ylCrVlNRb4g': {
        'series': '天台宗五時八教', 'ep': '第 8 集',
        'title': '天台宗五時八教要義（第 8 集）',
        'page_title': '第 8 集：化法四教的對照（一）｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-12-02', 'dur': '1 小時 52 分', 'iso': 'PT1H52M47S',
        'desc': '天台宗五時八教第八集：從教義特色、見道、空有、邊中、我與無我、斷惑、煩惱菩提、發心八個角度對照藏通別圓。',
        'lead': '第八集用「對照」的方式，把藏通別圓從八個角度比一遍：教義特色、見道、空有、邊中、我與無我、斷惑方法、煩惱與菩提、發心。同一件事，四教看法不同。',
        'points': [
            '各宗派與五時八教可以對照，但不能硬套。',
            '從「見道」看四教的深淺。',
            '從「空／有」「邊／中」看四教的差異。',
            '從「我／無我」與斷惑方法看修行路線。',
            '從發心看：為什麼要成佛。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 7 集：化法四教（下）：別教與圓教', 'HTstIxhZPNI.html'),
            ('同系列', '第 9 集：化法四教的對照（二）：四聖諦', 'okdmsqwEFJk.html'),
            ('法語問心', '發心、菩提心相關開示', '../ask.html?q=' + quote('發心 菩提心')),
        ],
        'prev': 'HTstIxhZPNI', 'next': 'okdmsqwEFJk',
    },
    'okdmsqwEFJk': {
        'series': '天台宗五時八教', 'ep': '第 9 集',
        'title': '天台宗五時八教要義（第 9 集）',
        'page_title': '第 9 集：化法四教的對照（二）：四聖諦｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-12-05', 'dur': '1 小時 49 分', 'iso': 'PT1H49M32S',
        'desc': '天台宗五時八教第九集：以四聖諦（苦集滅道）對照四教，並談生死涅槃與佛身。',
        'lead': '第九集換一個角度，用四聖諦（苦、集、滅、道）對照四教，再看生死與涅槃、佛身。同樣的四諦，四教的理解層層深入。',
        'points': [
            '苦諦：四教對「苦」的定義不同。',
            '集諦：從見思惑到無明惑。',
            '道諦：析空、體空、次第、圓融。',
            '滅諦與生死涅槃：不住生死，不住涅槃。',
            '佛身：法身、報身、應身。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 8 集：化法四教的對照（一）', 'ylCrVlNRb4g.html'),
            ('同系列', '第 10 集：權實與蓮華喻', 'dEVSI1bad5Q.html'),
            ('法語問心', '四聖諦相關開示', '../ask.html?q=' + quote('四聖諦 苦集滅道')),
        ],
        'prev': 'ylCrVlNRb4g', 'next': 'dEVSI1bad5Q',
    },
    'dEVSI1bad5Q': {
        'series': '天台宗五時八教', 'ep': '第 10 集',
        'title': '天台宗五時八教要義（第 10 集）',
        'page_title': '第 10 集：權實與蓮華喻｜天台宗五時八教要義｜殊曼讀心',
        'upload': '2025-12-09', 'dur': '1 小時 56 分', 'iso': 'PT1H56M13S',
        'desc': '天台宗五時八教第十集：權與實、蓮華四喻（為蓮故華、華開蓮現、華落蓮成、蓮成亦落）、全性起修與總複習。',
        'lead': '最後一集談「權」與「實」，用蓮華的成長作譬喻：為蓮故華（為實施權）、華開蓮現（開權顯實）、華落蓮成（廢權立實）、蓮成亦落（非權非實）。權實不二，性修一如。',
        'points': [
            '權是方便，實是究竟；沒有權，實說不出口。',
            '為蓮故華：為實施權。',
            '華開蓮現：開權顯實；華落蓮成：廢權立實。',
            '蓮成亦落：非權非實，權實不二。',
            '全性起修、性修不二：修行不離本性。',
            '總複習五時八教，回到日常運用。',
        ],
        'yt': True,
        'related': [
            ('同系列', '第 9 集：化法四教的對照（二）：四聖諦', 'okdmsqwEFJk.html'),
            ('法語問心', '權實、方便相關開示', '../ask.html?q=' + quote('方便 權實')),
            ('佛法覺音', '回到佛法覺音總覽', '../dharma-talks.html'),
        ],
        'prev': 'okdmsqwEFJk',
    },
}

SERIES_INFO = {
    '法華經全景': {'slug': 'fahua.html', 'desc': '從一佛乘思想，逐品走過二十八品：火宅、窮子、藥草、化城、衣珠，到普門品與普賢勸發品。'},
    '天台宗五時八教': {'slug': 'tiantai.html', 'desc': '從五時八教的判教，進入化儀四教、化法四教（藏通別圓），最後談權實與蓮華喻。'},
}

NAV = ('<header><div class="nav"><a class="brand" href="../index.html">殊曼讀心<small>shifu-shuman.org</small></a>'
       '<input type="checkbox" id="menu-toggle"><label for="menu-toggle" class="menu-btn" aria-label="選單">☰</label>'
       '<nav class="links"><a href="../index.html">首頁</a>'
       '<span class="has-sub"><a href="../about-me.html">見額法師</a><span class="submenu">'
       '<a href="../about-me.html">見額法師簡介</a><a href="../books.html">出版著作</a></span></span>'
       '<a href="../dharma-events.html">法訊</a>'
       '<span class="has-sub"><a href="../dharma-talks.html">佛法覺音</a><span class="submenu">'
       '<a href="../dharma-talks.html">佛法覺音總覽</a><a href="liuzu.html">六祖壇經系列</a>'
       '<a href="../shorts.html">短開示</a><a href="../ask.html">法語問心</a><a href="../chat.html">與師父對話</a></span></span>'
       '<a href="../pilgrimage.html">菩薩覺旅</a><a href="../articles/index.html">殊曼覺文</a>'
       '<a href="../faq.html">菩提覺見</a><a href="../wallpaper.html">法語桌布</a>'
       '<a href="../english.html">English</a>'
       '<button id="lang-toggle" class="lang-btn" aria-label="切換簡繁體">简</button></nav></div></header>')

TPL = '''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{page_title}</title><meta name="theme-color" content="#faf7f0">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="video.other">
<meta property="og:site_name" content="殊曼讀心">
<meta property="og:title" content="{title}｜見額法師">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://i.ytimg.com/vi/{id}/maxresdefault.jpg">
<meta property="og:video:url" content="https://www.youtube.com/embed/{id}">
<meta name="twitter:card" content="summary_large_image">
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-MZXHTLMV"></script>
<script>window.dataLayer = window.dataLayer || []; function gtag(){{dataLayer.push(arguments);}} gtag('js', new Date());</script>
<script type="application/ld+json">{ld_video}</script>
<script type="application/ld+json">{ld_crumb}</script>
<link rel="stylesheet" href="../style.css?v=3">
<script src="../js/site.js" defer></script>
</head><body>
{nav}
<main>
<div class="crumb"><a href="../index.html">首頁</a> › <a href="../dharma-talks.html">佛法覺音</a> › <a href="{series_href}">{series}</a> › {ep}</div>
<article class="card talk">
<p class="talk-series">{series}｜{ep}</p>
<h1>{title}</h1>
<p class="talk-meta">見額法師講授 · {upload} 上傳 · {dur}</p>

<div class="talk-player" id="player" data-id="{id}" data-title="{title}">
  <img src="https://i.ytimg.com/vi/{id}/maxresdefault.jpg" alt="{title}（見額法師講授）" loading="lazy"
       onerror="this.src='https://i.ytimg.com/vi/{id}/hqdefault.jpg'">
  <button class="talk-play" type="button" aria-label="播放影片">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>
  </button>
</div>

<p class="talk-lead">{lead}</p>

<h2>這一集在講什麼</h2>
<ul class="talk-points">{points}</ul>

<h2>章節</h2>
<ol class="talk-chapters">{chapters}</ol>

<h2>逐字稿</h2>
<details class="talk-tr">
<summary>展開逐字稿（約 {trlen} 字，字幕稿、未經人工校對）</summary>
<p class="talk-warn">以下文字取自影片字幕，可能有錯字、斷句不清或漏字；法義與正式引用請以影片為準。</p>
<div class="talk-text">{transcript}</div>
</details>

<nav class="talk-nav">{series_nav}</nav>

<div class="talk-rel">
<h2>延伸</h2>
<ul>{related}</ul>
</div>

<p class="talk-note">影片版權屬見額法師與殊曼讀心，本頁僅作嵌入與整理。</p>
</article>
</main>
<footer>Copyright © 2026 殊曼讀心<br>Email : buddhaworld2000@gmail.com</footer>
<script>
(function(){{
  var p=document.getElementById('player'); if(!p) return;
  var id=p.dataset.id, title=p.dataset.title, loaded=false;
  function play(sec){{
    p.innerHTML='<iframe src="https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&start='+(sec||0)+'" title="'+title+'" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>';
    p.classList.add('playing'); loaded=true;
  }}
  p.addEventListener('click',function(){{ if(!loaded) play(0); }});
  var chs=document.querySelectorAll('.talk-chapters button');
  for(var i=0;i<chs.length;i++){{
    chs[i].addEventListener('click',function(){{
      var s=parseInt(this.getAttribute('data-t'),10)||0;
      if(loaded){{
        p.querySelector('iframe').src='https://www.youtube-nocookie.com/embed/'+id+'?autoplay=1&start='+s;
      }} else {{ play(s); }}
      p.scrollIntoView({{behavior:'smooth',block:'center'}});
    }});
  }}
}})();
</script>
</body></html>
'''

CH_TPL = '<li><button type="button" data-t="{t}"><span class="ts">{ts}</span>{label}</button></li>'
REL_TPL = '<li><span class="k">{kind}</span><a href="{href}">{text}</a></li>'

MD_DIR = r'E:\誌麟\見額法師\arcrun知識庫'


def iso_dur(sec):
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    out = 'PT'
    if h:
        out += '%dH' % h
    if m:
        out += '%dM' % m
    if s or out == 'PT':
        out += '%dS' % s
    return out


def paragraphs_chars(text, size=190):
    text = re.sub(r'\s+', ' ', text).strip()
    out, buf = [], ''
    for ch in text:
        buf += ch
        if len(buf) >= size and ch in '。！？；':
            out.append(buf)
            buf = ''
        elif len(buf) >= size + 60:
            out.append(buf)
            buf = ''
    if buf:
        out.append(buf)
    return '\n'.join('<p>%s</p>' % html.escape(x) for x in out)


def paragraphs_lines(lines, size=150):
    out, buf = [], ''
    for line in lines:
        x = line.get('x', '')
        buf += x
        if len(buf) >= size and re.search(r'[。！？；]$', x):
            out.append(buf)
            buf = ''
        elif len(buf) >= size + 50:
            out.append(buf)
            buf = ''
    if buf:
        out.append(buf)
    return '\n'.join('<p>%s</p>' % html.escape(x) for x in out)


def get_transcript(meta):
    if meta.get('yt'):
        p = os.path.join(CACHE, meta['_id'] + '.json')
        if not os.path.exists(p):
            raise SystemExit('缺少字幕快取：%s（先跑 tools/fetch_talk_transcript.py %s）'
                             % (p, meta['_id']))
        lines = json.load(open(p, encoding='utf-8'))
        return paragraphs_lines(lines), sum(len(x['x']) for x in lines)
    name = meta.get('md')
    if name:
        fname = name if name.lower().endswith('.md') else name + '.md'
        p = os.path.join(MD_DIR, fname)
        if os.path.exists(p):
            s = open(p, encoding='utf-8').read()
            s = re.sub(r'^#.*\n', '', s, count=1)
            s = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', s)
            s = re.sub(r'\s+', ' ', s).strip()
            return paragraphs_chars(s), len(s)
    raise SystemExit('找不到逐字稿：%s' % meta.get('md'))


def build(vid, meta):
    meta['_id'] = vid
    db = {x['id']: x for x in json.load(open(os.path.join(ROOT, 'dharma-ask.json'), encoding='utf-8'))}
    item = db[vid]

    chapters = ''.join(
        CH_TPL.format(t=c['t'], ts=c['ts'], label=html.escape(c['l']))
        for c in item.get('ch', [])
    )
    points = ''.join('<li>%s</li>' % html.escape(x) for x in meta['points'])
    related = ''.join(REL_TPL.format(kind=k, href=h, text=html.escape(t)) for k, t, h in meta['related'])

    navs = []
    if meta.get('prev'):
        navs.append('<a class="prev" href="%s.html">← 上一集<span>%s</span></a>'
                    % (meta['prev'], html.escape(META[meta['prev']]['title'])))
    if meta.get('next'):
        navs.append('<a class="next" href="%s.html"><span>%s</span>下一集 →</a>'
                    % (meta['next'], html.escape(META[meta['next']]['title'])))
    series_nav = ''.join(navs) or '<span class="off">本系列目前只有這一集</span>'

    url = SITE + 'talks/' + vid + '.html'
    ld_video = {
        '@context': 'https://schema.org', '@type': 'VideoObject',
        'name': meta['title'], 'description': meta['desc'],
        'thumbnailUrl': ['https://i.ytimg.com/vi/%s/maxresdefault.jpg' % vid],
        'uploadDate': meta['upload'], 'duration': iso_dur(item['dur']),
        'embedUrl': 'https://www.youtube.com/embed/%s' % vid,
        'url': url, 'inLanguage': 'zh-Hant',
        'author': {'@type': 'Person', 'name': '見額法師'},
        'publisher': {'@type': 'Organization', 'name': '殊曼讀心', 'url': SITE},
        'isPartOf': {'@type': 'Course', 'name': meta['series']},
    }
    ld_crumb = {
        '@context': 'https://schema.org', '@type': 'BreadcrumbList',
        'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': '首頁', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': '佛法覺音', 'item': SITE + 'dharma-talks.html'},
            {'@type': 'ListItem', 'position': 3, 'name': meta['series'], 'item': SITE + 'dharma-talks.html'},
            {'@type': 'ListItem', 'position': 4, 'name': meta['title'], 'item': url},
        ],
    }
    transcript, trlen = get_transcript(meta)
    page_title = meta.get('page_title') or ('%s｜%s %s｜殊曼讀心' % (meta['title'], meta['series'], meta['ep']))
    page = TPL.format(
        title=meta['title'], page_title=page_title,
        series=meta['series'], series_href=SERIES_INFO.get(meta['series'], {}).get('slug', '../dharma-talks.html'),
        ep=meta['ep'], desc=meta['desc'], url=url,
        id=vid, upload=meta['upload'], dur=meta['dur'], lead=meta['lead'],
        points=points, chapters=chapters, transcript=transcript,
        trlen='{:,}'.format(trlen), series_nav=series_nav,
        related=related, nav=NAV,
        ld_video=json.dumps(ld_video, ensure_ascii=False, separators=(',', ':')),
        ld_crumb=json.dumps(ld_crumb, ensure_ascii=False, separators=(',', ':')),
    )
    path = os.path.join(OUT, vid + '.html')
    open(path, 'w', encoding='utf-8').write(page)
    ensure_gtm(path)
    print('寫入 talks/%s.html（逐字稿 %d 字）' % (vid, trlen))


def _cards(series):
    items = [(vid, m) for vid, m in META.items() if m['series'] == series]
    items.sort(key=lambda x: int(re.search(r'\d+', x[1]['ep']).group()))
    out = ''
    for vid, m in items:
        out += ('<a class="talk-card" href="%s.html">'
                '<img src="https://i.ytimg.com/vi/%s/mqdefault.jpg" alt="%s" loading="lazy"'
                ' onerror="this.src=\'https://i.ytimg.com/vi/%s/hqdefault.jpg\'">'
                '<span class="body"><span class="ep">%s</span><b>%s</b><span class="dur">%s</span></span>'
                '</a>') % (vid, vid, html.escape(m['title']), vid, m['ep'],
                           html.escape(m['title']), m['dur'])
    return out, len(items)


def build_series(series):
    info = SERIES_INFO[series]
    cards, n = _cards(series)
    url = SITE + 'talks/' + info['slug']
    page = '''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{series}｜{n} 集｜殊曼讀心</title><meta name="theme-color" content="#faf7f0">
<meta name="description" content="{desc} 共 {n} 集，每集附章節時間碼與逐字稿。">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{series}｜{n} 集｜殊曼讀心">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="https://i.ytimg.com/vi/{first}/maxresdefault.jpg">
<link rel="stylesheet" href="../style.css?v=3">
<script src="../js/site.js" defer></script>
</head><body>
{nav}
<main>
<div class="crumb"><a href="../index.html">首頁</a> › <a href="../dharma-talks.html">佛法覺音</a> › <a href="index.html">單集導讀</a> › {series}</div>
<div class="card">
<p class="talk-series">系列</p>
<h1 style="font-size:1.5rem;line-height:1.45;margin:6px 0 4px">{series}</h1>
<p class="talk-meta">見額法師講授 · 共 {n} 集</p>
<p class="talk-lead">{desc}</p>
<div class="talk-grid">{cards}</div>
<p class="talk-note">各集逐字稿取自影片字幕，未經人工校對，法義以影片為準。</p>
<p><a class="btn" href="index.html">回單集導讀</a><a class="btn" href="../dharma-talks.html">回佛法覺音</a></p>
</div>
</main>
<footer>Copyright © 2026 殊曼讀心<br>Email : buddhaworld2000@gmail.com</footer>
</body></html>
'''.format(series=series, n=n, desc=info['desc'], url=url,
             first=next(v for v, m in META.items() if m['series'] == series),
             nav=NAV, cards=cards)
    open(os.path.join(OUT, info['slug']), 'w', encoding='utf-8').write(page)
    ensure_gtm(os.path.join(OUT, info['slug']))
    print('寫入 talks/%s（%s，%d 集）' % (info['slug'], series, n))


def build_hub():
    def card(href, title, count, desc):
        return ('<a class="series-card" href="%s"><span class="series-eyebrow">系列</span>'
                '<b>%s</b><span class="series-count">%s</span><span class="series-desc">%s</span>'
                '<span class="series-more">進入系列 →</span></a>') % (href, title, count, desc)

    cards = (
        card('fahua.html', '法華經全景', '12 集', SERIES_INFO['法華經全景']['desc'])
        + card('tiantai.html', '天台宗五時八教', '10 集', SERIES_INFO['天台宗五時八教']['desc'])
        + card('liuzu.html', '六祖壇經講座', '7 集', '從見性成佛、禪宗核心思想，到行由品與各品大綱，逐集讀《壇經》。')
    )
    page = '''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>單集導讀｜殊曼讀心</title><meta name="theme-color" content="#faf7f0">
<meta name="description" content="見額法師單集導讀：法華經全景 12 集、天台宗五時八教 10 集、六祖壇經 7 集。每集附章節時間碼與逐字稿。">
<link rel="canonical" href="https://shifu-shuman.org/talks/">
<meta property="og:type" content="website">
<meta property="og:title" content="單集導讀｜殊曼讀心">
<meta property="og:description" content="法華經全景、天台宗五時八教、六祖壇經，逐集導讀。">
<meta property="og:url" content="https://shifu-shuman.org/talks/">
<meta property="og:image" content="https://i.ytimg.com/vi/G_KniQ7W1Eg/maxresdefault.jpg">
<link rel="stylesheet" href="../style.css?v=3">
<script src="../js/site.js" defer></script>
</head><body>
''' + NAV + '''
<main>
<div class="crumb"><a href="../index.html">首頁</a> › <a href="../dharma-talks.html">佛法覺音</a> › 單集導讀</div>
<div class="card">
<p class="talk-series">單集導讀</p>
<h1 style="font-size:1.5rem;line-height:1.45;margin:6px 0 4px">佛法覺音｜單集導讀</h1>
<p class="talk-lead">把長篇講座拆成單集：摘要、章節時間碼、逐字稿，可以依主題跳著看，也可以從第一集順著看。</p>
<div class="series-grid">''' + cards + '''</div>
<p class="talk-note">逐字稿取自影片字幕，未經人工校對，法義以影片為準。</p>
</div>
</main>
<footer>Copyright © 2026 殊曼讀心<br>Email : buddhaworld2000@gmail.com</footer>
</body></html>
'''
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)
    ensure_gtm(os.path.join(OUT, 'index.html'))
    print('寫入 talks/index.html（系列總覽）')


def main():
    os.makedirs(OUT, exist_ok=True)
    for vid, meta in META.items():
        build(vid, meta)
    for series in SERIES_INFO:
        build_series(series)
    build_hub()


if __name__ == '__main__':
    main()
