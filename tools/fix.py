"""Готовит гид к публикации: python3 tools/fix.py <исходный SOL_Guide.html>
В исходнике Manrope — обрезок из PDF с пустыми знаками: Safari теряет «?», цифры и «+», Chrome отвергает файл целиком."""
import base64, pathlib, re, sys
here = pathlib.Path(__file__).parent
s = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')

def put(old, new, count=1):
    global s
    n = s.count(old)
    if n != count: raise SystemExit(f'ожидалось {count}, найдено {n}: {old[:80]}')
    s = s.replace(old, new)

put('<meta charset="utf-8"/>', '<meta charset="utf-8"/><meta name="robots" content="noindex"/>')

font = base64.b64encode((here / 'manrope.woff2').read_bytes()).decode()
s, n = re.subn(r'@font-face\{font-family:Manrope;src:url\([^)]*\)\}',
               lambda m: '@font-face{font-family:Manrope;font-weight:200 800;src:url("data:font/woff2;base64,' + font + '") format("woff2")}', s)
if n != 1: raise SystemExit('не найден шрифт Manrope')

# Обводка утолщала сверхтонкий обрезок; у полного шрифта есть настоящие начертания
put('font-family:Manrope,sans-serif;-webkit-text-stroke:.31px}', 'font-family:Manrope,-apple-system,"Segoe UI",Arial,sans-serif;font-weight:450;-webkit-text-size-adjust:100%;text-size-adjust:100%}')
put('-webkit-text-stroke:0;', '')
put('.plus{-webkit-text-stroke:0}', '')

# Стрелки рисуем сами: знака ↗ в шрифте нет, айфон подставляет вместо него синий эмодзи.
# Последнее слово держим вместе со стрелкой, чтобы она не уезжала на строку одна
arrow = '<svg class="arr" viewBox="0 0 10 10" aria-hidden="true"><path d="M1.5 8.5l7-7M3 1.5h5.5V7"/></svg>'
s = re.sub(r'([^\s<>]{1,30}) ↗', lambda m: f'<span class="nw">{m[1]}{arrow}</span>', s).replace('↗', arrow)

s = re.sub(r'(?<=\d) (?=(?:₽|г|мл)(?![а-яё]))', '\u00a0', s)  # «25 г» и «350 ₽» не разрываются
s = re.sub(r'<strong>(\d+–\d+ секунд)</strong>', r'<strong class="nw">\1</strong>', s)
s = re.sub(r'\. (<a href="#[\w-]+">Фото и )', r'<br>\1', s)  # ссылка на фото в таблицах — с новой строки

# Огрехи вёрстки
put('</style></head>', '''
.arr{width:.6em;height:.6em;fill:none;stroke:currentColor;stroke-width:1.3;stroke-linecap:round;stroke-linejoin:round;margin-left:.32em}
.help-link .arr{width:11px;height:11px;margin:0;display:block}.nw{white-space:nowrap}
.plus,.rate-card summary:after{line-height:1}
.answer ul{margin:0 0 10px;padding-left:23px}.answer>:last-child{margin-bottom:0}
.answer .note+*,.answer .sample+*,.answer .path+*{margin-top:14px}.answer .note+.rate-heading{margin-top:22px}
.legend>span{display:block;position:relative;padding-left:20px}.legend .dot{position:absolute;left:0;top:.42em}
@media(min-width:900px){.nav a{padding:9px 11px}.mixes{grid-template-columns:1fr 1fr}}
</style></head>''')

# «61 вопрос», а не «61 вопросов»
put("sections.length+' разделов · '+qs.length+' вопросов'",
    "sections.length+' '+plural(sections.length,'раздел','раздела','разделов')+' · '+qs.length+' '+plural(qs.length,'вопрос','вопроса','вопросов')")
put('let previous=null;', "const plural=(n,a,b,c)=>n%10===1&&n%100!==11?a:n%10>1&&n%10<5&&(n%100<12||n%100>14)?b:c; let previous=null;")

(here.parent / 'index.html').write_text(s, encoding='utf-8')
text = re.sub(r'<(script|style)\b.*?</\1>|<[^>]+>', '', s, flags=re.S)
print('готово; редкие знаки в тексте:', ''.join(sorted({c for c in text if ord(c) > 0x45f})))
