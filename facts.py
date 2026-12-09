"""Small editorial catalog. Keep identifiers stable; never reuse an old ID."""
from dataclasses import dataclass
from html import escape
from random import choice
from typing import Collection


@dataclass(frozen=True)
class Fact:
    key: str
    category: str
    text: str
    source: str


NASA = "https://science.nasa.gov"
NOAA = "https://oceanservice.noaa.gov/facts"
NOAA_FISHERIES = "https://www.fisheries.noaa.gov/species"
FACTS = (
    Fact("coral-colony", "Природа", "Коралл, похожий на куст, часто не одно животное, а целая колония крошечных полипов.", f"{NOAA}/coral.html"),
    Fact("sea-star-feet", "Природа", "Морская звезда ходит по дну на множестве крошечных трубчатых ножек. Они же помогают ей ловить добычу.", "https://graysreef.noaa.gov/education/creature-feature.html"),
    Fact("narwhal-tooth", "Природа", "Бивень нарвала не рог, а длинный зуб. У большинства самок он не вырастает наружу.", f"{NOAA_FISHERIES}/narwhal"),
    Fact("whale-baleen", "Природа", "У усатых китов вместо зубов пластины из кератина, того же материала, из которого сделаны наши ногти. Ими кит процеживает воду.", f"{NOAA_FISHERIES}/fin-whale"),
    Fact("orca-dolphin", "Природа", "Косатка относится к семейству дельфиновых. Это самый крупный его представитель.", f"{NOAA_FISHERIES}/killer-whale"),
    Fact("whale-song", "Природа", "У горбатых китов самцы поют длинные песни. Песни меняются со временем, а киты из одной популяции обычно поют схожие версии.", f"{NOAA_FISHERIES}/humpback-whale"),
    Fact("coral-dark", "Природа", "Кораллы живут и глубоко в океане, куда не доходит солнечный свет. Эти виды не полагаются на фотосинтез, чтобы получить пищу.", "https://coastalscience.noaa.gov/science-areas/coral-ecosystem/deep-sea-corals/"),
    Fact("ocean-blue", "Природа", "Океан выглядит синим не только из-за неба. Вода сильнее поглощает красную часть видимого света, чем синюю.", f"{NOAA}/oceanblue.html"),
    Fact("tide-two-bulges", "Природа", "Во многих местах за сутки бывает два прилива: Луна создает приливные выступы и на ближней, и на дальней стороне Земли.", "https://oceanservice.noaa.gov/education/tutorial_tides/tides03_gravity.html"),
    Fact("ocean-oxygen", "Природа", "Примерно половину кислорода, который производится на Земле, вырабатывают океанические организмы, в том числе крошечный фитопланктон.", f"{NOAA}/ocean-oxygen.html"),
    Fact("wright-first", "История", "Первый полет самолета братьев Райт длился всего 12 секунд. В тот же день четвертый полет продлился уже 59 секунд.", "https://airandspace.si.edu/collection-objects/wright-1903-flyer/nasm_A19610048000"),
    Fact("apollo-11-first", "История", "Пока Нил Армстронг и Базз Олдрин высаживались на Луну, третий участник экспедиции, Майкл Коллинз, оставался на лунной орбите.", "https://www.nasa.gov/mission/apollo-11/"),
    Fact("apollo-8-first", "История", "Первый полет людей вокруг Луны был на «Аполлоне-8». В этот полет экипаж не садился на поверхность.", "https://www.nasa.gov/mission/apollo-8/"),
    Fact("apollo-15-rover", "История", "Первый лунный автомобиль использовал экипаж «Аполлона-15» в 1971 году. На Землю машину не забрали.", "https://www.nasa.gov/mission/apollo-15/"),
    Fact("voyager-golden-record", "История", "Оба «Вояджера» несут позолоченные пластинки со звуками Земли, музыкой и приветствиями на десятках языков.", f"{NASA}/mission/voyager/voyager-golden-record-overview/"),
    Fact("voyager-2-ice-giants", "История", "«Вояджер-2» пролетел и мимо Урана, и мимо Нептуна. Среди земных аппаратов он пока единственный посетил обе планеты.", f"{NASA}/mission/voyager/voyager-2/"),
    Fact("moon-same-side", "Космос", "Луна поворачивается вокруг своей оси за то же время, за которое обходит Землю. Поэтому мы обычно видим одну и ту же ее сторону.", f"{NASA}/moon/facts/"),
    Fact("mercury-solar-day", "Космос", "От рассвета до следующего рассвета на Меркурии проходит 176 земных суток. Это два меркурианских года.", f"{NASA}/mercury/facts/"),
    Fact("venus-hotter", "Космос", "Венера горячее Меркурия, хотя находится дальше от Солнца. Ее плотная атмосфера удерживает тепло.", f"{NASA}/venus/facts/"),
    Fact("venus-rotation", "Космос", "Венера вращается в обратном направлении по сравнению с большинством планет. Солнце там восходит на западе.", f"{NASA}/venus/facts/"),
    Fact("mars-olympus", "Космос", "Олимп на Марсе, самый большой вулкан в Солнечной системе, примерно втрое выше Эвереста.", f"{NASA}/mars/facts/"),
    Fact("mars-sol", "Космос", "Марсианские сутки длиннее земных примерно на 40 минут. Для них даже есть отдельное слово: сол.", f"{NASA}/mars/facts/"),
    Fact("jupiter-fast-day", "Космос", "Юпитер, самая большая планета Солнечной системы, успевает повернуться вокруг своей оси примерно за 10 часов.", f"{NASA}/jupiter/facts/"),
    Fact("jupiter-red-spot", "Космос", "Большое красное пятно Юпитера не пятно на поверхности, а гигантский атмосферный вихрь.", f"{NASA}/jupiter/facts/"),
    Fact("saturn-ring-particles", "Космос", "Кольца Сатурна не сплошные. Они состоят из частиц льда и камня: одни размером с пылинку, другие гораздо крупнее.", f"{NASA}/saturn/facts/"),
    Fact("saturn-hexagon", "Космос", "На северном полюсе Сатурна есть облачный вихрь с шестью сторонами. Его форма заметна на снимках из космоса.", f"{NASA}/saturn/facts/"),
    Fact("uranus-sideways", "Космос", "Уран вращается почти лежа на боку. Из-за этого каждый из его полюсов надолго оказывается то на свету, то в темноте.", f"{NASA}/uranus/facts/"),
    Fact("neptune-winds", "Космос", "На Нептуне ветер разгоняется примерно до 2 000 километров в час. Это самые быстрые ветры среди планет Солнечной системы.", f"{NASA}/neptune/facts/"),
    Fact("ceres-belt", "Космос", "Между Марсом и Юпитером, внутри пояса астероидов, находится карликовая планета Церера.", f"{NASA}/dwarf-planets/ceres/facts/"),
    Fact("sun-light", "Космос", "Свет идет от Солнца до Земли около восьми минут. Мы всегда видим Солнце с небольшой задержкой.", f"{NASA}/sun/facts/"),
)


def choose_unseen_fact(seen: Collection[str], catalog: tuple[Fact, ...] = FACTS) -> Fact | None:
    remaining = [fact for fact in catalog if fact.key not in seen]
    return choice(remaining) if remaining else None


def render_fact(fact: Fact, *, scheduled: bool) -> str:
    label = "Факт дня" if scheduled else "Новый факт"
    return (
        f"✨ <b>{label} · {escape(fact.category)}</b>\n\n"
        f"{escape(fact.text)}\n\n"
        f'<a href="{escape(fact.source, quote=True)}">Источник</a>'
    )
