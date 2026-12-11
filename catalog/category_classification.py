"""Approved part-type category rules; uncertain names stay put."""
import re

EXTERIOR_ROOT = "bamperebi-da-tskhaurebi"
EXTERIOR_CHILDREN = (
    ("bamperebi", "ბამპერები", "შეარჩიე წინა და უკანა ბამპერები ავტომობილის მარკის, მოდელისა და წლის მიხედვით."),
    ("bamperis-detalebi", "ბამპერის დეტალები", "მოძებნე ბამპერის ხუფები, ჩანართები და სხვა შესაბამისი დეტალები."),
    ("frtebi", "ფრთები", "შეარჩიე ავტომობილის ფრთა და გადაამოწმე მოდელი, გამოშვების წელი და მხარე."),
    ("kapotebi", "კაპოტები", "შეადარე ავტომობილის კაპოტები მოდელის, წლისა და პროდუქტის აღწერაში მითითებული მასალის მიხედვით."),
    ("tskhaurebi-da-badeebi", "ცხაურები და ბადეები", "მოძებნე ავტომობილის ცხაურები და ბადეები შესაბამისი მოდელისა და წლისთვის."),
    ("moldingebi-da-dekoratiuli-detalebi", "მოლდინგები და დეკორატიული დეტალები", "მოძებნე ავტომობილის მოლდინგები და გარეთა მოსაპირკეთებელი დეტალები."),
    ("sanisle-faris-charchoebi", "სანისლე ფარის ჩარჩოები", "შეარჩიე სანისლე ფარის ბუდე ან ჩარჩო ავტომობილის ვერსიისა და წლის მიხედვით."),
    ("karebi-da-sabarguli", "კარები და საბარგული", "მოძებნე ავტომობილის კარები და საბარგული შესაბამისი მოდელისა და გამოშვების წლის მიხედვით."),
)


def suggest_exterior_category(name):
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    # Owner-approved cross-family corrections use part names, never SKU series.
    if any(token in value for token in ("სალასკ", "სამაგრ", "ბრეკეტ")) or value == "აკუმულიატორის სადგამი":
        return "dzaris-samagrebi-da-breketebi"
    if re.search(r"კაპ(?:ო)?ტის\s+(?:პეტლ|ანჯამ|საკეტ|ჩამკეტ|ჯოხ)", value):
        return "kapotis-anjamebi-da-saketebi"
    if "ბალკის ფეხი" in value:
        return "balkebi"
    if any(token in value for token in ("პადკრილნიკ", "ბრიზგავკ", "ბრიზგავიკ", "საწმენდი დაფა")):
        return "padkrilnikebi-da-shida-safarebi"
    if "საბუქსირ" in value:
        return "bamperis-detalebi"
    # A complete bumper kit remains a bumper even when fog lights are included.
    if (re.match(r"^(?:(?:წინა|უკანა|ქვედა|ზედა)\s+)*ბამპერი(?:\s|$|[-(])", value)
            or re.match(r"^(?:(?:წინა|უკანა)\s+)?ბამპერის\s+კომპლექტი(?:\s|$)", value)):
        return "bamperebi"
    # Assembly vs accessory boundaries take precedence over broad keywords.
    if (re.search(r"სანისლე(?:ს|\s+ფარის)?\s+(?:ბუდე|ბუდის\s+წარბი|ჩარჩო|ხუფი|წარბი)", value)
            or "ნიკელიანი ბუდე" in value):
        return "sanisle-faris-charchoebi"
    if re.search(r"ცხაურ[აი]|ბადე", value):
        return "tskhaurebi-da-badeebi"
    if any(token in value for token in ("მოლდ", "დეკორატიულ", "ლაბავოის სამკუთხედ", "კარნიზ", "ემბლემა")):
        return "moldingebi-da-dekoratiuli-detalebi"
    if re.match(r"^(?:(?:წინა|უკანა|შუა)\s+)?ბამპერის\s+", value):
        return "bamperis-detalebi"
    if re.match(r"^(?:(?:წინა|უკანა)\s+)?(?:კრილო|ფრთა)(?:\s|$|[-(])", value):
        # A possessive name (კრილოს/ფრთის) does not match an assembly.
        return "frtebi"
    if re.match(r"^კაპოტი(?:\s|$|[-(])", value):
        return "kapotebi"
    if "კარები" in value or re.search(r"\bკარი\b", value) or value == "საბარგული":
        return "karebi-da-sabarguli"
    return None


MIRRORS_ROOT = "sarkeebi"
MIRRORS_CHILDREN = (
    ("gverditi-sarkeebi", "გვერდითი სარკეები", "შეარჩიე გვერდითი სარკე ავტომობილის მოდელის, წლის, მხარისა და პროდუქტის აღწერაში მითითებული ფუნქციების მიხედვით."),
    ("sarkis-khufebi", "სარკის ხუფები", "მოძებნე სარკის ზედა და ქვედა ხუფები ავტომობილის მოდელის, წლისა და მხარის მიხედვით."),
)


def suggest_mirror_category(name):
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    if re.match(r"^სარკის\s+(?:(?:ზედა|ქვედა)\s+)?ხუფი(?:\s|$|[-(,])", value):
        return "sarkis-khufebi"
    if re.match(r"^სარკე(?:\s|$|[-(])", value):
        return "gverditi-sarkeebi"
    return None


LIGHTING_ROOT = "ganateba"
LIGHTING_CHILDREN = (
    ("tsina-farebi", "წინა ფარები", "შეარჩიე წინა ფარები ავტომობილის მოდელის, წლის, მხარისა და აღწერაში მითითებული ვერსიის მიხედვით."),
    ("ukana-farebi-da-stopebi", "უკანა ფარები და სტოპები", "მოძებნე უკანა ფარები და სტოპები ფრთაზე ან საბარგულზე დასაყენებლად შესაბამისი მოდელისა და წლისთვის."),
    ("sanisle-farebi", "სანისლე ფარები", "შეარჩიე წინა და უკანა სანისლე ფარები ავტომობილის მოდელის, წლისა და შესაბამისი ვერსიის მიხედვით."),
    ("amreklebi", "ამრეკლები", "მოძებნე ავტომობილის უკანა ამრეკლები და მათი კომპლექტები მოდელის, წლისა და მხარის მიხედვით."),
)


def suggest_lighting_category(name):
    """Separate working lamps from trim/mounts before testing broad lamp names."""
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    if any(token in value for token in ("სამაგრ", "სალასკ", "ბრეკეტ")):
        return "dzaris-samagrebi-da-breketebi"
    if "ამრეკლის ბუდე" in value:
        return "bamperis-detalebi"
    if "სანისლე" in value and any(token in value for token in ("მოლდინგ", "ჩარჩო", "ბუდე", "ხუფი")):
        return "sanisle-faris-charchoebi"
    if "ამრეკლ" in value:
        return "amreklebi"
    # Rear fog lamps belong with fog lamps, even when named 'სანისლე უკანა სტოპი'.
    if "სანისლე" in value or "ტუმანიკ" in value:
        return "sanisle-farebi"
    if "სტოპ" in value or value.startswith("უკანა ფარი"):
        return "ukana-farebi-da-stopebi"
    if value.startswith("წინა ფარ"):
        return "tsina-farebi"
    return None


BODY_ROOT = "dzaris-natsilebi"
COOLING_ROOT = "radiatorebi-da-gagrileba"
COOLING_CHILDREN = (
    ("radiatorebi", "რადიატორები", "შეარჩიე წყლისა და კონდიციონერის რადიატორები, ინტერკულერები და სხვა გამაგრილებლები შესაბამისი ავტომობილისთვის."),
    ("ventilatorebi-da-difuzorebi", "ვენტილატორები და დიფუზორები", "მოძებნე გაგრილების ვენტილატორები, დიფუზორები, მათი კომპლექტები და ჩარჩოები ავტომობილის მოდელის მიხედვით."),
    ("radiatoris-zhaluzebi", "რადიატორის ჟალუზები", "შეარჩიე რადიატორის ჟალუზები და მოტორიანი კომპლექტები ავტომობილის მოდელისა და წლის მიხედვით."),
    ("gafartoebis-avzebi", "გაფართოების ავზები", "მოძებნე ძრავის გამაგრილებელი სითხის გაფართოების ავზები შესაბამისი მოდელისა და გამოშვების წლისთვის."),
    ("tsylis-pompebi-da-milebi", "წყლის პომპები და მილები", "მოძებნე ძრავის გაგრილების წყლის პომპები, მილები და მათი შესაბამისი შეერთებები."),
    ("minis-saretskhi-sistema", "მინის სარეცხი სისტემა", "შეარჩიე მინის სარეცხი სითხის ავზები, ტუმბოები და კომპლექტები ავტომობილის მოდელისა და წლის მიხედვით."),
)


def suggest_cooling_category(name, oem=""):
    """Keep washer and coolant systems distinct; only approved mounts cross roots."""
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    oem_key = re.sub(r"[^a-z0-9]", "", str(oem or "").casefold()).removesuffix("pfm")
    if (("რადიატორის" in value or "წყლის ავზის" in value)
            and any(token in value for token in ("სამაგრ", "დამჭერ", "ბრეკეტ"))):
        return "dzaris-samagrebi-da-breketebi"
    if oem_key in {
        "86631al00a", "86631an00a", "5g0955453j", "5ng955453", "86631fl040", "86631al01a",
        "86631sg020", "86631fj300", "dgj167480", "lj6z17618b", "86631fj440", "86631al050",
        "86631xc00a", "76841tvaa01", "853150e150", "86611sg010", "86611sg000", "86611an00a",
    } or value.startswith("წყლის ავზის მატორჩიკი"):
        return "minis-saretskhi-sistema"
    if value in {"რაშირიწელი", "რაშირიტელი"}:
        return "gafartoebis-avzebi"
    if "ჟალუზ" in value:
        return "radiatoris-zhaluzebi"
    if value.startswith(("დიფუზორ", "ვინტილატორ", "ვინტილიატორ", "ვენტილატორ")):
        return "ventilatorebi-da-difuzorebi"
    if "წყლის პომპ" in value or value in {"წყლის მილი", "ძრავის წყლის მილი"}:
        # Preserve the engine classifier's verified charge-air exceptions.
        if oem_key in {"5c0145770a", "04e145673"}:
            return None
        return "tsylis-pompebi-da-milebi"
    if "რადიატორი" in value or "რაიდიატორი" in value:
        return "radiatorebi"
    return None


ENGINE_ROOT = "dzravi-zetebi-da-filtrebi"
ELECTRICAL_ROOT = "eleqtrooba"
SUSPENSION_ROOT = "savali-natsilebi"
SUSPENSION_CHILDREN = (
    ("amortizatorebi-da-saqrdenebi", "ამორტიზატორები და საყრდენები", "შეარჩიე ამორტიზატორები, ზედა საყრდენები და მათი საკისრები ავტომობილის მოდელისა და წლის მიხედვით."),
    ("gitarebi-da-berketebi", "გიტარები და ბერკეტები", "მოძებნე საკიდრის გიტარები, ბერკეტები და ნახევარმთვარეები შესაბამისი ავტომობილისთვის."),
    ("sharavoebi-da-sachis-detalebi", "შარავოები და საჭის დეტალები", "შეარჩიე შარავოები, საჭის წიაგები და ნაკანეჩნიკები პროდუქტის მოდელისა და მხარის მიხედვით."),
    ("stabilizatoris-detalebi", "სტაბილიზატორის დეტალები", "მოძებნე წინა და უკანა სტაბილიზატორის დამაკავშირებელი დეტალები ავტომობილის მოდელის მიხედვით."),
    ("tulkebi-da-rezinebi", "ტულკები და რეზინები", "შეარჩიე საკიდრის ტულკები და სტაბილიზატორის რეზინები შესაბამისი ავტომობილისთვის."),
    ("tsabkebi-da-borblis-detalebi", "ცაბკები და ბორბლის დეტალები", "მოძებნე ცაბკები, ბორბლის შპილკები, ბოლტები და შესაბამისი დეტალები."),
    ("qumbarebi-da-nakhevargherdzebi", "ყუმბარები და ნახევარღერძები", "შეარჩიე ყუმბარები და ნახევარღერძის კომპლექტები ავტომობილის მოდელისა და წლის მიხედვით."),
    ("samukhruche-natsilebi", "სამუხრუჭე ნაწილები", "შეარჩიე სამუხრუჭე ხუნდები და შესაბამისი ნაწილები ავტომობილის მოდელის, წლისა და პროდუქტის აღწერის მიხედვით."),
)


def suggest_suspension_category(name, oem=""):
    """Known rear-link OEMs use arms; unverified rear-link names stay for review."""
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    oem_key = re.sub(r"[^a-z0-9]", "", str(oem or "").casefold())
    if oem_key in {"20250fg021", "20250fl010"}:
        return "gitarebi-da-berketebi"
    if "უკანა" in value and "ნაკანეჩნიკ" in value:
        return None  # Do not infer an unidentified rear link from its informal name.
    if oem_key == "26296fj020" or re.match(r"^(?:(?:წინა|უკანა|სამუხრუჭე)\s+)*ხუნდები(?:\s|$|[-(])", value):
        return "samukhruche-natsilebi"
    if value.startswith("პადმატორნი"):
        return "dzravis-detalebi"
    if value == "პადკარობაჩნი":
        return "gadacemis-kolofis-natsilebi"
    if "ამორტიზატორ" in value or value == "ჩაშკის პაჩებნიკი":
        return "amortizatorebi-da-saqrdenebi"
    if "გიტარა" in value or "ნახევარმთვარე" in value:
        return "gitarebi-da-berketebi"
    if "ტულკა" in value or "სუხოი რეზინა" in value:
        return "tulkebi-da-rezinebi"
    if "სტერჟინ" in value:
        return "stabilizatoris-detalebi"
    if "შარავოი" in value or "ნაკანეჩნიკი" in value or value == "უდარნი":
        return "sharavoebi-da-sachis-detalebi"
    if ("ცაბკ" in value or value.startswith("წერო ") or value == "დისკის ბოლტი"):
        return "tsabkebi-da-borblis-detalebi"
    if "ყუმბარა" in value:
        return "qumbarebi-da-nakhevargherdzebi"
    return None


ENGINE_CHILDREN = (
    ("filtrebi", "ფილტრები", "შეარჩიე ჰაერისა და სალონის ფილტრები ავტომობილის მოდელისა და გამოშვების წლის მიხედვით."),
    ("haeris-filtris-korpusebi-da-khufebi", "ჰაერის ფილტრის კორპუსები და ხუფები", "მოძებნე ჰაერის ფილტრის ყუთები, კორპუსები და ხუფები შესაბამისი ავტომობილისთვის."),
    ("dzravis-detalebi", "ძრავის დეტალები", "მოძებნე ძრავის კარტერები, კოლექტორები, დროსელები და სხვა დეტალები მოდელისა და პროდუქტის აღწერის მიხედვით."),
    ("gadacemis-kolofis-natsilebi", "გადაცემათა კოლოფის ნაწილები", "მოძებნე გადაცემათა კოლოფის კარტერები, პრაკლადკები და შესაბამისი დეტალები ავტომობილის მოდელისა და პროდუქტის აღწერის მიხედვით."),
)


def suggest_engine_category(name, oem=""):
    """Known OEM conflicts override names within the approved engine/filter family."""
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    oem_key = re.sub(r"[^a-z0-9]", "", str(oem or "").casefold())
    if oem_key == "04e103600":
        return "dzravis-detalebi"  # Engine oil sump, despite local gearbox label.
    if oem_key == "09g321370" or "კარობკის კარტერი" in value:
        return "gadacemis-kolofis-natsilebi"
    if oem_key == "1j0919379":
        return ELECTRICAL_ROOT  # Ambient-temperature sensor, not coolant sensor.
    if oem_key in {"5c0145770a", "04e145673", "5c0129618c"}:
        return "dzravis-detalebi"  # Charge-air/intake pipes, not coolant pipes.
    if oem_key in {"03c145749b", "5c0122291c", "06j121065fd"}:
        return COOLING_ROOT
    if "წყლის პომპ" in value or "წყლის მილი" in value:
        return COOLING_ROOT
    if "ჰაერის ფილტრ" in value and any(token in value for token in ("ხუფ", "ყუთ", "კორპუს")):
        return "haeris-filtris-korpusebi-da-khufebi"
    if value in {"ჰაერის ფილტრი", "სალონის ფილტრი"}:
        return "filtrebi"
    if ("კოლექტორ" in value or "დროსელ" in value or "საქშენ" in value
            or re.match(r"^(?:მატორის|ძრავის)\s+კარტერი(?:\s|$)", value)):
        return "dzravis-detalebi"
    return None


BODY_CHILDREN = (
    ("kapotis-anjamebi-da-saketebi", "კაპოტის ანჯამები და საკეტები", "მოძებნე კაპოტის ანჯამები, საკეტები, ჯოხები და შესაბამისი დეტალები ავტომობილის მოდელისა და წლის მიხედვით."),
    ("padkrilnikebi-da-shida-safarebi", "ძარის საფარები და დამცავები", "შეარჩიე პადკრილნიკები, ბრიზგავიკები, ფრთისა და საქარე მინის შესაბამისი დამცავი საფარები მოდელისა და წლის მიხედვით."),
    ("dzaris-samagrebi-da-breketebi", "სამაგრები და ბრეკეტები", "მოძებნე ძარის ნაწილების სამაგრები, ბრეკეტები, სალასკები და დამჭერები."),
    ("ekranebi-da-mati-detalebi", "ეკრანები და მათი დეტალები", "შეარჩიე ავტომობილის ეკრანი, მისი ზედა, ქვედა ან გვერდითი ნაწილი და შესაბამისი სამაგრები."),
    ("balkebi", "ბალკები", "მოძებნე ავტომობილის ბალკები და გადაამოწმე პროდუქტის მოდელი, წელი და შესრულების ვერსია."),
    ("dzravis-damtsavebi", "ძრავის დამცავები", "შეარჩიე ძრავის დამცავი საფარი შესაბამისი მოდელისა და წლის მიხედვით."),
    ("haeris-mimmartvelebi-da-shemkrebi", "ჰაერის მიმმართველები და შემკრებები", "მოძებნე ჰაერის მიმმართველები, შემკრებები და შემშვები დეტალები ავტომობილისთვის."),
    ("salonisa-da-sabargulis-detalebi", "სალონისა და საბარგულის დეტალები", "მოძებნე სალონისა და საბარგულის მოსაპირკეთებელი საფარები, ხუფები, ყუთები და შესაბამისი დეტალები."),
)


def suggest_body_category(name, oem=""):
    """Part type and confirmed OEM references only; never company SKU digits."""
    value = re.sub(r"\s+", " ", str(name or "")).strip().casefold()
    oem_key = re.sub(r"[^a-z0-9]", "", str(oem or "").casefold())
    if oem_key in {"108417400d", "113541000a"}:
        return "bamperis-detalebi"  # Confirmed front lower valance / rear fascia diffuser.
    if "ჰაერის ფილტრ" in value and any(token in value for token in ("ხუფ", "კორპუს", "ყუთ", "საფარ")):
        return ENGINE_ROOT
    if ("აირბეგის ხუფ" in value or oem_key in {"108167499h", "109585800d", "111600300c"}
            or value == "საბარგულის ყუთი"):
        return "salonisa-da-sabargulis-detalebi"
    if ("ბრიზგავიკ" in value or "ბრიზგავკ" in value
            or "კრილოს ზედა პლასტმას" in value or "კრილოს ზედა პლასმას" in value
            or value == "წყლის შემკრები საქარე მინის"
            or oem_key in {"17a821111", "17a821112", "108167500b"}):
        return "padkrilnikebi-da-shida-safarebi"
    if re.match(r"^წყლის ავზი(?:\s|$|[-(])", value):
        return COOLING_ROOT  # Owner confirmed the body-root tank is cooling-related.
    if (oem_key in {"52811fn10a", "107673200h"}
            or value == "ჟალუზი" or value.startswith("ჰაერის შემკრების ჟალუზი")):
        return COOLING_ROOT
    if "დიფუზორ" in value:
        if re.search(r"\b(?:9|11)\s*ფრთ", value) or oem_key == "107708400d":
            return COOLING_ROOT
        return None  # Do not mistake a decorative bumper diffuser for a cooling fan.
    if "ეკრან" in value:
        return "ekranebi-da-mati-detalebi"  # Includes its own brackets, not generic mounts.
    if re.search(r"კაპ(?:ო)?ტის\s+(?:პეტლ|ანჯამ|საკეტ|ჩამკეტ|ჯოხ)", value):
        return "kapotis-anjamebi-da-saketebi"
    if "პადკრილნიკ" in value or re.search(r"(?:ფრთის|კრილოს)\s+შიდა\s+(?:საფარ|დამცავ)", value):
        return "padkrilnikebi-da-shida-safarebi"
    if "ბალკ" in value or "ბამპერის ძელის ფეხი" in value:
        return "balkebi"
    if re.search(r"(?:ძრავის|მატორის)\s+დამცავ", value):
        return "dzravis-damtsavebi"
    if "ჰაერ" in value and any(token in value for token in ("მიმმართ", "მიმმარტ", "მიმართველ", "შემკრ", "შემშვ")):
        return "haeris-mimmartvelebi-da-shemkrebi"
    if any(token in value for token in ("სამაგრ", "ბრეკეტ", "სალასკ", "დამჭერ")):
        return "dzaris-samagrebi-da-breketebi"
    return None
