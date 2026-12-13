import os
from pathlib import Path
root = Path(__file__).resolve().parents[1]
out = Path(os.environ.get('FALLS_OUT',root/'outputs')).resolve()
out.mkdir(exist_ok=True, parents=True)
from pathlib import Path
import base64,json
import pandas as pd
o=out
h="""<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>تكرار السقوط | تحليل بيانات الرعاية الصحية</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f0f5f5;font:17px/1.8 Tahoma,Arial;color:#153652}main{max-width:1080px;margin:auto;padding:16px}header{background:#10354b;color:white;padding:30px 5%;border-radius:18px;border-bottom:6px solid #14aa96}h1{font-size:clamp(25px,4vw,39px);margin:.3em 0}h2{font-size:22px;margin:0 0 10px;color:#006c63}p{margin:.6em 0}section,article{margin:16px 0;padding:22px;background:white;border-radius:16px;break-inside:avoid}button,select{background:#edf4f4;border:1px solid #a5c9c6;border-radius:8px;padding:9px 14px;font:inherit;color:#144054;cursor:pointer;margin:4px}button.on{background:#056d64;color:white}a{color:#00675f}img{width:100%;height:auto;display:block;margin:16px auto}summary{cursor:pointer;font-weight:bold;color:#006c63}.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:15px 0}.row div{background:#eef5f6;border-radius:10px;padding:13px}.row strong{display:block;color:#046e66;font:700 26px/1.6 Arial;direction:ltr;text-align:right}small{color:#4c6375}.bar{height:14px;background:#e3eeee;border-radius:10px;overflow:hidden}.bar i{display:block;height:100%;background:#077d71}.warning{border-right:4px solid #bf572b;padding:6px 14px;background:#fff4e9}nav{margin:14px 0}nav a{margin:7px;display:inline-block}h3{font-size:18px}bdi{font-family:Arial} @media print{button,nav{display:none} section{break-inside:auto}}</style>
<main><header>تحليل بيانات الرعاية الصحية &nbsp; / &nbsp; دراسة استكشافية
<p lang="en" dir="ltr">Explainable Machine Learning for Identifying Recurrent Falls in Adults Aged 45 Years and Older Using Large-Scale Healthcare Data</p><h1>من أبلغ عن سقوط متكرر خلال السنة الماضية؟</h1>
<p><b>الفئة المستهدفة</b> بالغون بعمر 45 سنة فأكثر يعيشون في المجتمع، بمن فيهم متوسّطو العمر وكبار السن.</p>
<p><b>السقوط</b> هو حدث غير مقصود يفقد فيه الشخص توازنه أثناء المشي أو الوقوف أو الانتقال من وضعية إلى أخرى، فيستقر على الأرض أو على سطح أدنى منه، سواء نتجت عن ذلك إصابة أم لا. ويُستثنى من ذلك التغيير المتعمد في الوضعية.</p>
<p>سقوطان فأكثر خلال 12 شهرًا = سقوط متكرر. من تعثّر واستعاد توازنه دون الاستقرار على مستوى أدنى لا يُحسب ضمن السقوط.</p></header>
<nav><a href="#rates">الفئات</a><a href="#signals">الأخطاء</a><a href="#plots">الرسوم</a><a href="#tech">التقنيات</a></nav>
<section id="rates"><h2>استكشف العينة الأمريكية</h2>
<label>السنة <select id="year"><option>2023</option><option>2020</option></select></label>
<label>المجموعة <select id="group"><option value="All">الجميع</option><option value="Female">النساء</option><option value="Male">الرجال</option><option>45-54</option><option>55-64</option><option>65-74</option><option value="75+">75 فأكثر</option></select></label>
<div class="row" id="cards" aria-live="polite"></div>
<small>العدد من سجلات العينة الفعلية. تأخذ النسبة الموزونة في الحسبان اختلاف أوزان المشاركين في المسح. تخص الخيارات هذا القسم فقط.</small>
<h3>مقارنة العمر والصحة العامة في السنة المختارة</h3>
<label>الصحة المبلّغ عنها <select id="health"><option value="1">ممتازة</option><option value="2">جيدة جدًا</option><option value="3">جيدة</option><option value="4">مقبولة</option><option value="5" selected>سيئة</option></select></label><div id="healthbars"></div><small>النسب موزونة لكل فئة عمرية على حدة. الحد الأعلى للمقياس 50%. لا يطبّق مرشح المجموعة أعلاه على هذه المقارنة.</small></section>
<section id="signals"><h2>ماذا يحدث عند تغيير عتبة التصنيف؟</h2><p>تجربة على نتائج XGBoost في 2023. رفع العتبة يجعل تصنيف الشخص ضمن مجموعة السقوط المتكرر أصعب. النتائج لكل ألف شخص بعد تطبيق أوزان المسح.</p>
<div id="buttons"></div><div id="errors" aria-live="polite"></div>
<p class="warning">الحالة الفائتة هنا شخص أبلغ عن سقوط متكرر ولم تصنّفه الخوارزمية كذلك. هذه أمثلة تعليمية لفهم المفاضلة بين الأخطاء، ولا تصلح لاختيار عتبة علاجية.</p></section>
<section id="plots"><h2>معرض التحليل • 12 شكلًا و24 لوحة</h2><label>المرحلة <select id="stage"><option value="0">جميع المراحل</option><option value="1">البيانات الخام والمعالجة</option><option value="2">التحليل الاستكشافي</option><option value="3">التقييم والتفسير</option><option value="4">المقارنة البرازيلية</option></select></label></section>"""
titles=[
('قبل التنظيف وبعد تحديد العينة','الرمز 88 يعني عدم وقوع سقوط، والرمزان 77 و99 لإجابات غير صالحة للتحليل. استُبعدت الإجابات غير المعروفة والمرفوضة والفارغة، ثم طُبّق شرط العمر. العمود الأخير يبيّن عدد الحالات داخل العينة.'),
('القيم المفقودة','كان مؤشر كتلة الجسم الأكثر فقدًا. استخدمنا وسيط كل متغير في بيانات التدريب. ملء الخلايا لا يزيل عدم اليقين في القيمة الأصلية.'),
('تكرار السقوط والإصابة','بين من توافرت لهم إجابة صالحة عن الإصابة في 2023، بلغت نسبة إصابة واحدة على الأقل 47.04% مع التكرار مقابل 35.13% مع سقطة واحدة. قد ترتفع النسبة لأن فرص التعرض للإصابة أكثر.'),
('العمر والجنس','المشاركون في عامي المسح عينتان مقطعيتان. لا تعني الخطوط أننا تابعنا الأشخاص أنفسهم وهم يتقدمون في العمر.'),
('العمر والصحة العامة','داخل عمر 45–54 في 2023، تراوحت النسبة بين 4.4% عند من وصفوا صحتهم بالممتازة و41.4% عند من وصفوها بالسيئة. لم نثبت اتجاه السبب.'),
('القيود الوظيفية','يمثل الطرف البرتقالي وجود المشكلة. في 2023 أبلغ 32.8% ممن لديهم صعوبة في المشي عن سقوط متكرر مقابل 7.6% من دون هذه الصعوبة.'),
('تمييز الحالات ودقة التصنيف','يتفوق النموذجان ذوا المدخلات الـ17 على النموذجين المبسطين. AUC تقيس ترتيب درجات الحالات مقارنة بغيرها، ولا تعبّر عن نسبة الإجابات الصحيحة.'),
('المعايرة','يقارن كل موضع متوسط الدرجات بالنسبة المرصودة ضمن عُشر من العينة. وقوع النقطة أسفل القطر يعني أن متوسط تقدير النموذج أعلى من النسبة المرصودة.'),
('مفاضلة العتبات','انظر إلى القسم التفاعلي أعلاه. ترتفع النوعية عند رفع العتبة، لكن عدد الحالات الفائتة يرتفع معها.'),
('ما الذي أثّر في درجات النموذج؟','كانت صعوبة المشي الأبرز في تحليل TreeSHAP، ثم أيام اعتلال الصحة البدنية. في اللوحة اليمنى يرمز الأحمر إلى قيمة أعلى للمدخل ويعبّر المحور الأفقي عن مقدار مساهمته في الدرجة. لا تعني الأهمية السببية.'),
('فروق الأداء بين المجموعات','قيمة AUC أقل عند عمر 65 فأكثر مقارنة بأعمار 45–64. هذه المقارنة لا تحسم العدالة أو صلاحية الاستخدام السريري.'),
('البرازيل • حدود التحقق الخارجي','من بين 80 مشاركًا بعمر 45 سنة فأكثر أبلغ أربعة فقط عن تكرار السقوط. اختُبر نموذجا العمر والجنس وإضافة مؤشر الكتلة فقط. درجة التوازن تحليل وصفي مستقل.')]
for i,(title,caption) in enumerate(titles,1):
 stage=1 if i<=2 else 2 if i<=6 else 3 if i<=11 else 4
 h+=f'<article data-step="{stage}"><h2>{i}　{title}</h2><p>{caption}</p><img loading="lazy" src="data:image/png;base64,'+base64.b64encode((o/f'F{i:02}.png').read_bytes()).decode()+'" alt="'+title+'"></article>'
h+="""
<section id="tech"><h2>أين تدخل التقنيات الطبية الحديثة؟</h2>
<p>لم يجمع المسح إشارات حسّاسات أو صورًا. هذه مسارات بحثية مستقلة، ولم تُستخدم لتدريب النماذج.</p>
<details open><summary>الحسّاسات القابلة للارتداء</summary>تسجّل التسارع والدوران وتسمح بقياس تذبذب خطوات المشي. في مراجعة عام 2026 شملت 20 دراسة بلغت الحساسية المجمّعة 55% والنوعية 89%. اختلاف مخرجات الدراسات يمنع مقارنة هذه الأرقام مباشرة بأداء نموذجنا. <a href="https://pubmed.ncbi.nlm.nih.gov/41889634/">المرجع</a></details>
<details><summary>كاميرات العمق وتحليل الحركة</summary>يمكن أتمتة توقيت النهوض من الكرسي والمشي والعودة. دراسة تجريبية في 2026 قارنت القياسات الآلية بقياسات اختصاصيين، وتبقى الحاجة إلى تحقق مستقبلي. <a href="https://pubmed.ncbi.nlm.nih.gov/42050345/">المرجع</a></details>
<details><summary>الواقع الافتراضي والتأهيل</summary>بحثت تجربة عشوائية في التوازن والخوف من السقوط. تحسّن الثقة بالتوازن لا يثبت وحده انخفاض عدد السقطات. <a href="https://pubmed.ncbi.nlm.nih.gov/42223906/">المرجع</a></details>
</section><p>المصادر　<a href="https://www.cdc.gov/brfss/annual_data/annual_2020.html">BRFSS 2020</a>　<a href="https://www.cdc.gov/brfss/annual_data/annual_2023.html">BRFSS 2023</a>　<a href="https://physionet.org/content/hbedb/1.0.0/">HBEDB</a></p><small>لوحة تعليمية للفريق. جميع المؤشرات تخص تاريخ السقوط المبلّغ عنه خلال السنة السابقة.</small></main><script>"""
for n in ['groups','thresholds','heat']:h+='const '+n+'='+pd.read_csv(o/(n+'.csv')).to_json(orient='records')+';\n'
h+="""
const el=id=>document.getElementById(id), pc=n=>(n*100).toFixed(2)+'%',card=(title,val)=>'<div>'+title+'<strong>'+val+'</strong></div>';
function update(){
let g=groups.find(x=>x.Year==el('year').value&&x.Group==el('group').value);
el('cards').innerHTML=card('عدد المشاركين',g.N.toLocaleString('en-US'))+card('حالات التكرار',g.Events.toLocaleString('en-US'))+card('النسبة الخام',pc(g.Raw))+card('النسبة الموزونة',pc(g.Weighted));
el('healthbars').innerHTML=heat.filter(x=>x.Year==el('year').value&&x.Health==el('health').value).map(x=>'<bdi>'+['45–54','55–64','65–74','75+'][x.AgeBand]+'</bdi>　<bdi>'+pc(x.Rate)+'</bdi>　<small>حجم الفئة '+x.N.toLocaleString('en-US')+'</small><div class="bar"><i style="width:'+200*x.Rate+'%"></i></div>').join('')}
for(let k of ['year','group','health'])el(k).onchange=update;update();
function cut(v){
let t=thresholds.find(x=>x.Cohort==='Temporal'&&x.Cut==v);
el('errors').innerHTML='<div class="row">'+card('الحساسية',pc(t.Sens))+card('النوعية',pc(t.Spec))+card('القيمة التنبؤية الإيجابية',pc(t.PPV))+'</div><div class="row">'+card('إجمالي المصنّفين إيجابيًا',Math.round(t.Flag*1000))+card('إنذارات خاطئة',Math.round(t.FP1000))+card('حالات فائتة',Math.round(t.FN1000))+'</div>';
document.querySelectorAll('button').forEach(b=>b.className=b.value==v?'on':'')}
for(let n of [.1,.2,.3,.5]){let b=document.createElement('button');b.value=n;b.textContent=n.toFixed(2);b.onclick=()=>cut(n);el('buttons').append(b)}cut(.2);
el('stage').onchange=function(){document.querySelectorAll('article').forEach(a=>a.hidden=this.value!='0'&&a.dataset.step!=this.value)}
</script></html>"""
(out/'Dashboard-AR.html').write_text(h)
