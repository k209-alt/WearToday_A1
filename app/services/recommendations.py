from __future__ import annotations

import random

# 6 variants per band per language.
RECS = {
    'ru': {
        'very_cold': [
            'Наденьте тёплое пальто, шапку, шарф, перчатки и закрытую обувь.',
            'Лучше выбрать максимально тёплую верхнюю одежду, слои и защиту для рук и головы.',
            'Нужны утеплённая куртка, шапка, шарф, перчатки и обувь без открытых участков.',
            'Одевайтесь по максимуму тепло: термослой, верхняя куртка, шапка и перчатки.',
            'Ставка на тепло: плотная куртка, утеплённые штаны, шапка и шарф.',
            'Берите всё тёплое сразу: слой одежды, тёплая куртка, шарф и перчатки.',
        ],
        'cold': [
            'Подойдёт тёплая куртка, шапка и лёгкие перчатки.',
            'Лучше надеть свитер или худи, сверху куртку и закрытую обувь.',
            'Выбирайте тёплую верхнюю одежду и слой под неё.',
            'Нужна куртка по сезону, а при ветре — шарф и перчатки.',
            'Одежда должна быть тёплой, но без лишней тяжести: куртка, свитер, обувь закрытая.',
            'Соберите комфортный тёплый комплект: куртка, кофта, обувь и, при необходимости, шапка.',
        ],
        'cool': [
            'Хватит лёгкой куртки или ветровки, плюс кофта под низ.',
            'Одевайтесь слоями: футболка, худи и лёгкая верхняя одежда.',
            'Подойдёт лёгкая куртка или толстовка с закрытой обувью.',
            'Лучше иметь с собой слой сверху на случай прохладного ветра.',
            'Комфортно будет в свитшоте, лёгкой куртке и удобной обуви.',
            'Наденьте что-то среднее по теплу: кофта и лёгкая верхняя одежда.',
        ],
        'mild': [
            'Обычно достаточно футболки и тонкой кофты или рубашки.',
            'Подойдёт лёгкая одежда, а сверху можно взять тонкую куртку на вечер.',
            'Комфортно будет в базовом слое и лёгком верхнем слое.',
            'Выбирайте одежду без сильного утепления, но с возможностью накинуть слой.',
            'Обычный городской набор: футболка, штаны/джинсы и лёгкая кофта.',
            'Надевайте лёгкую и удобную одежду, а куртку держите при себе.',
        ],
        'warm': [
            'Подойдёт лёгкая одежда: футболка, шорты или тонкие штаны.',
            'Лучше выбрать дышащую ткань и минимум слоёв.',
            'Одевайтесь легко, но не забывайте про солнцезащиту и воду.',
            'Комфортно будет в лёгкой футболке и свободной одежде.',
            'Ставка на лёгкость: тонкая одежда, удобная обувь и минимум лишнего.',
            'Лучше надеть что-то лёгкое и светлое, чтобы не перегреваться.',
        ],
        'hot': [
            'Наденьте максимально лёгкую и свободную одежду, пейте воду и избегайте тяжёлых слоёв.',
            'Подойдёт очень лёгкая дышащая одежда, головной убор и вода с собой.',
            'Лучше выбрать светлую свободную одежду и не перегружать образ слоями.',
            'Одевайтесь максимально легко, чтобы не было жарко в течение дня.',
            'Нужна одежда, которая хорошо пропускает воздух, плюс защита от солнца.',
            'Сделайте ставку на лёгкость: свободная футболка, лёгкие штаны или шорты.',
        ],
    },
    'en': {
        'very_cold': [
            'Wear a warm coat, hat, scarf, gloves, and closed shoes.',
            'Choose maximum insulation: layers, winter outerwear, and protection for hands and head.',
            'A padded jacket, hat, scarf, gloves, and warm shoes are the safest choice.',
            'Dress as warmly as possible: thermal layer, outer jacket, hat, and gloves.',
            'Go for thick outerwear, warm pants, hat, scarf, and gloves.',
            'Take all the warm layers: thermal base, warm jacket, scarf, and gloves.',
        ],
        'cold': [
            'A warm jacket, hat, and light gloves should work well.',
            'A sweater or hoodie plus a jacket and closed shoes is a good choice.',
            'Wear warm outerwear with a layer underneath.',
            'Use a season-appropriate jacket, and add scarf or gloves if it is windy.',
            'Keep it warm but not heavy: jacket, sweater, and closed shoes.',
            'Build a comfortable warm outfit: jacket, top layer, shoes, and maybe a hat.',
        ],
        'cool': [
            'A light jacket or windbreaker with a sweatshirt underneath is enough.',
            'Dress in layers: T-shirt, hoodie, and a light outer layer.',
            'A light jacket and closed shoes should be comfortable.',
            'Keep a spare layer with you in case the wind feels colder.',
            'A sweatshirt, light jacket, and comfortable shoes will work nicely.',
            'Wear something moderately warm: a top layer and a light jacket.',
        ],
        'mild': [
            'A T-shirt with a thin hoodie or shirt is usually enough.',
            'Light clothes are fine, and you can take a thin jacket for the evening.',
            'Comfortable basic layers with a light top layer work well.',
            'Choose clothes without heavy insulation, but keep an extra layer handy.',
            'A normal city outfit: T-shirt, pants or jeans, and a light sweater.',
            'Go for light and comfortable clothing, and keep a jacket nearby.',
        ],
        'warm': [
            'Light clothing works best: T-shirt, shorts, or thin trousers.',
            'Choose breathable fabric and keep layering to a minimum.',
            'Dress lightly, and do not forget water and sun protection.',
            'A light T-shirt and loose clothes should feel comfortable.',
            'Keep it simple: thin clothes, comfortable shoes, and no extra layers.',
            'Wear something light and bright to avoid overheating.',
        ],
        'hot': [
            'Wear very light, loose clothing, drink water, and avoid heavy layers.',
            'Choose breathable clothes, a hat, and carry water with you.',
            'Light-colored loose clothing is the best choice today.',
            'Dress as lightly as possible so you stay comfortable through the day.',
            'Go for airy clothes and sun protection.',
            'Pick a very light outfit: loose T-shirt, light trousers or shorts.',
        ],
    },
    'uz': {
        'very_cold': [
            'Issiq palto, bosh kiyim, sharf, qo‘lqop va yopiq oyoq kiyim kiying.',
            'Eng issiq ustki kiyim, qatlamlar va qo‘l-boshni himoya qiladigan kiyim tanlang.',
            'Issiq kurtka, bosh kiyim, sharf, qo‘lqop va yopiq oyoq kiyim mos keladi.',
            'Maksimal issiq kiying: ichki qatlam, ustki kurtka, bosh kiyim va qo‘lqop.',
            'Qalin kurtka, issiq shim, bosh kiyim va sharf yaxshi tanlov.',
            'Hammasini issiq variantdan oling: qatlam, issiq kurtka, sharf va qo‘lqop.',
        ],
        'cold': [
            'Issiq kurtka, bosh kiyim va yengil qo‘lqop mos keladi.',
            'Sviter yoki xudi ustidan kurtka va yopiq oyoq kiyim kiying.',
            'Mavsumga mos issiq ustki kiyim tanlang.',
            'Shamol bo‘lsa, sharf va qo‘lqop ham kerak bo‘ladi.',
            'Issiq, lekin og‘ir bo‘lmagan kiyim: kurtka, sviter, yopiq oyoq kiyim.',
            'Qulay issiq kiyim tuzing: kurtka, кофта, oyoq kiyim va kerak bo‘lsa bosh kiyim.',
        ],
        'cool': [
            'Yengil kurtka yoki shamol o‘tkazmaydigan ustki kiyim va ichidan кофта yetarli.',
            'Qatlam bilan kiying: футболka, xudi va yengil ustki qatlam.',
            'Yengil kurtka va yopiq oyoq kiyim qulay bo‘ladi.',
            'Sovuq shamol bo‘lsa, qo‘shimcha qatlam olib yuring.',
            'Svishot, yengil kurtka va qulay oyoq kiyim yaxshi bo‘ladi.',
            'O‘rtacha issiq kiyim kiying: кофта va yengil ustki qatlam.',
        ],
        'mild': [
            'Odatda футболка va yupqa кофта yoki ko‘ylak yetadi.',
            'Yengil kiyim mos keladi, kechga esa yupqa kurtka olib yuring.',
            'Asosiy yengil qatlamlar bilan qulay bo‘ladi.',
            'Qalin issiqliksiz kiyim tanlang, qo‘shimcha qatlam bo‘lsa yaxshi.',
            'Oddiy shahar uslubi: футболка, shim yoki джинси va yengil кофта.',
            'Yengil va qulay kiyim kiying, kurtkani yoningizda saqlang.',
        ],
        'warm': [
            'Yengil kiyim mos keladi: футболка, short yoki yupqa shim.',
            'Nafas oladigan mato va kam qatlam tanlang.',
            'Yengil kiying, suv va quyoshdan himoya haqida unutmang.',
            'Yengil футболka va erkin kiyim qulay bo‘ladi.',
            'Eng sodda variant: yupqa kiyim, qulay oyoq kiyim va ortiqcha qatlam yo‘q.',
            'Yengil va ochiq rangli kiyim issiqda qulayroq bo‘ladi.',
        ],
        'hot': [
            'Juda yengil va keng kiyim kiying, suv iching va og‘ir qatlamlardan saqlaning.',
            'Nafas oladigan yengil kiyim, bosh kiyim va suv olib yuring.',
            'Och rangli erkin kiyim eng yaxshi tanlov.',
            'Kun bo‘yi qulay bo‘lishi uchun maksimal yengil kiying.',
            'Havo o‘tkazadigan kiyim va quyoshdan himoya kerak.',
            'Juda yengil outfit tanlang: keng футболka, yengil shim yoki short.',
        ],
    },
}


def temp_band(temp_c: float) -> str:
    if temp_c <= -10:
        return 'very_cold'
    if temp_c <= 0:
        return 'cold'
    if temp_c <= 10:
        return 'cool'
    if temp_c <= 20:
        return 'mild'
    if temp_c <= 30:
        return 'warm'
    return 'hot'


def outfit_recommendation(temp_c: float, lang: str) -> str:
    lang = lang if lang in RECS else 'en'
    band = temp_band(temp_c)
    return random.choice(RECS[lang][band])
