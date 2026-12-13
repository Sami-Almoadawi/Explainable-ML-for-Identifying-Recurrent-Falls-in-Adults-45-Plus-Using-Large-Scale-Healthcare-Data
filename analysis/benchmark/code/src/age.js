// Run with Node.js. The two arrays hold dashboard exports.
const [groups,thresholds]=[[{"Year":2020,"Group":"All","N":260037,"Events":36102,"Raw":0.138834089,"Weighted":0.1242499124},{"Year":2020,"Group":"Female","N":145963,"Events":20605,"Raw":0.1411659119,"Weighted":0.1308209201},{"Year":2020,"Group":"Male","N":114074,"Events":15497,"Raw":0.1358504129,"Weighted":0.1167844907},{"Year":2020,"Group":"45-54","N":56459,"Events":6667,"Raw":0.1180856905,"Weighted":0.106842351},{"Year":2020,"Group":"55-64","N":72499,"Events":10283,"Raw":0.1418364391,"Weighted":0.1233846588},{"Year":2020,"Group":"65-74","N":76625,"Events":10386,"Raw":0.13554323,"Weighted":0.1258028736},{"Year":2020,"Group":"75+","N":54454,"Events":8766,"Raw":0.1609799096,"Weighted":0.1537377682},{"Year":2023,"Group":"All","N":288978,"Events":40709,"Raw":0.1408723155,"Weighted":0.128893667},{"Year":2023,"Group":"Female","N":158592,"Events":22803,"Raw":0.1437840496,"Weighted":0.134554357},{"Year":2023,"Group":"Male","N":130386,"Events":17906,"Raw":0.137330695,"Weighted":0.1224917009},{"Year":2023,"Group":"45-54","N":57857,"Events":6682,"Raw":0.1154916432,"Weighted":0.1057704196},{"Year":2023,"Group":"55-64","N":73725,"Events":10760,"Raw":0.1459477789,"Weighted":0.1343553531},{"Year":2023,"Group":"65-74","N":87316,"Events":12290,"Raw":0.1407531266,"Weighted":0.1327213266},{"Year":2023,"Group":"75+","N":70080,"Events":10977,"Raw":0.156635274,"Weighted":0.149995691}],[{"Cohort":"Internal","Cut":0.1,"Count":18798,"Flag":0.3536567383,"Sens":0.7107768495,"Spec":0.6978843728,"PPV":0.2534788244,"FP1000":264.0122440474,"FN1000":36.4773600656},{"Cohort":"Internal","Cut":0.2,"Count":9163,"Flag":0.1750777944,"Sens":0.5068467386,"Spec":0.8728045272,"PPV":0.3651202642,"FP1000":111.153343864,"FN1000":62.197403802},{"Cohort":"Internal","Cut":0.3,"Count":4946,"Flag":0.0976984963,"Sens":0.3628961937,"Spec":0.9405759765,"PPV":0.46847334,"FP1000":51.9293554364,"FN1000":80.3527134639},{"Cohort":"Internal","Cut":0.5,"Count":1560,"Flag":0.0340012811,"Sens":0.1655919397,"Spec":0.984990449,"PPV":0.6142345762,"FP1000":13.1165186197,"FN1000":105.2370918526},{"Cohort":"Temporal","Cut":0.1,"Count":118212,"Flag":0.3953743107,"Sens":0.7592088519,"Spec":0.658460642,"PPV":0.2475052382,"FP1000":297.5170977538,"FN1000":31.03645407},{"Cohort":"Temporal","Cut":0.2,"Count":59947,"Flag":0.2043996292,"Sens":0.5691711496,"Spec":0.8495739641,"PPV":0.3589172687,"FP1000":131.0370725557,"FN1000":55.5311103805},{"Cohort":"Temporal","Cut":0.3,"Count":31741,"Flag":0.1127897497,"Sens":0.3964675434,"Spec":0.9291847713,"PPV":0.4530744652,"FP1000":61.6875941674,"FN1000":77.7915114926},{"Cohort":"Temporal","Cut":0.5,"Count":10023,"Flag":0.0384931446,"Sens":0.1740240558,"Spec":0.9815607518,"PPV":0.582716714,"FP1000":16.0625458492,"FN1000":106.4630683148}]];
const sum=a=>a.reduce((x,y)=>x+y,0),I=[0,1,2,3],K=[0,1];
function counts(year){
 const g=groups.filter(r=>r.Year==year), all=g.find(r=>r.Group==='All');
 const d=['45-54','55-64','65-74','75+'].map(k=>g.find(r=>r.Group==k)).map(r=>[r.N-r.Events,r.Events]);
 if(sum(d.flat())!==all.N||sum(d.map(r=>r[1]))!==all.Events)throw Error('totals');
 return d;
}
let seed=42;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function draw(w){let p=rand()*sum(w);for(let i=0;i<w.length;i++){p-=w[i];if(p<0)return i}return w.length-1}
const empty=()=>I.map(()=>[0,0]),total=d=>K.map(k=>sum(d.map(a=>a[k])));
function fit(d,method){
 const [n,p]=total(d),w=method==='Weight'?n/p:1;
 let a=d.map(r=>r.slice());
 if(method==='ROS')for(let j=0;j<n-p;j++)a[draw(d.map(r=>r[1]))][1]++;
 if(method==='RUS'){
 const remain=d.map(r=>r[0]);for(let row of a)row[0]=0;
 for(let j=0;j<p;j++){let i=draw(remain);remain[i]--;a[i][0]++}
 }
 if(n+p===260037)observed[method]=a;
 function weighted(x){return x.map(([u,v])=>[u,v*w])}
 const t=weighted(a),m=total(t),rate=r=>r[1]/sum(r);
 let b=0,c=0;
 for(let q=0;q<20;q++){
 let u=0,v=0,h=0,g=0,l=0;
 for(let i of I){let f=1/(1+Math.exp(-b-c*i)),r=t[i][1]-sum(t[i])*f,z=sum(t[i])*f*(1-f);
 u+=r;v+=r*i;h+=z;g+=z*i;l+=z*i*i}
 b+=(l*u-g*v)/(h*l-g*g);c+=(h*v-g*u)/(h*l-g*g)
 }
 function tree(x){
 let scores=[];
 function split(lo,hi){let parent=total(x.slice(lo,hi)),best=Infinity,cut=0;
 for(let j=lo+1;j<hi;j++){
 let loss=sum([x.slice(lo,j),x.slice(j,hi)].map(s=>{let [a,b]=total(s);return a*b/(a+b)}));
 if(loss<best&&loss<parent[0]*parent[1]/sum(parent)){best=loss;cut=j}}
 if(cut){split(lo,cut);split(cut,hi)}else for(let i=lo;i<hi;i++)scores[i]=rate(parent)}
 split(0,4);return scores
 }
 let forest=I.map(()=>0),flat=a.flat(),nobs=sum(flat),cum=flat.map((_,i)=>sum(flat.slice(0,i+1)));
 for(let j=0;j<64;j++){
 let sample=empty();
 for(let k=0;k<nobs;k++){let u=rand()*nobs,i=0;while(u>=cum[i])i++;sample[i>>1][i%2]++}
 let s=tree(weighted(sample));for(let i of I)forest[i]+=s[i]/64
 }
 let gauss=I.map(i=>rate(K.map(k=>{
 let mu=sum(I.map(j=>t[j][k]*j))/m[k],v=sum(I.map(j=>t[j][k]*(j-mu)**2))/m[k];
 return m[k]*Math.exp(-((i-mu)**2)/(2*v))/Math.sqrt(v)})));
 return {Logistic:I.map(i=>1/(1+Math.exp(-b-c*i))),CART:tree(t),Forest:forest,GNB:gauss}
}
function metric(tn,fp,fn,tp){
 let n=tn+fp+fn+tp,rec=tp/(tp+fn),spec=tn/(tn+fp),den=Math.sqrt((tp+fp)*(tp+fn)*(tn+fp)*(tn+fn));
 const expected=((tn+fp)*(tn+fn)+(tp+fn)*(tp+fp))/(n*n);
 return {tn,fp,fn,tp,kappa:((tn+tp)/n-expected)/(1-expected),gmean:Math.sqrt(rec*spec),fnr:1-rec,fpr:1-spec,npv:tn+fn?tn/(tn+fn):null,f2:5*tp/(5*tp+4*fn+fp),acc:(tn+tp)/n,bal:(rec+spec)/2,rec,spec,ppv:tp+fp?tp/(tp+fp):null,f1:2*tp/(2*tp+fp+fn),mcc:den?(tp*tn-fp*fn)/den:null}
}
function score(s,d){
 let [n,p]=total(d),brier=sum(I.map(i=>d[i][0]*s[i]**2+d[i][1]*(1-s[i])**2))/(n+p);
 let auc=0,ap=0;
 for(let i of I){
 let below=sum(I.map(j=>d[j][0]*(s[j]<s[i]?1:s[j]===s[i]?.5:0)));
 let above=total(d.filter((r,j)=>s[j]>=s[i]));
 auc+=below*d[i][1]/(n*p);ap+=d[i][1]*above[1]/sum(above)/p}
 let [tn,fn]=total(d.filter((r,i)=>s[i]<.5));
 let logloss=-sum(I.map(i=>d[i][1]*Math.log(s[i])+d[i][0]*Math.log1p(-s[i])))/(n+p);
 let ece=sum(Array.from({length:10},(_,j)=>Math.abs(sum(I.map(i=>Math.min(9,Math.floor(10*s[i]))===j?d[i][1]-s[i]*sum(d[i]):0)))))/(n+p);
 return {logloss,ece,...metric(tn,n-tn,fn,p-fn),auc,ap,brier,mean:sum(I.map(i=>s[i]*sum(d[i])))/(n+p)}
}
const train=counts(2020),test=counts(2023),folds=Array.from({length:5},empty);
for(let k of K){let w=train.map(r=>r[k]),n=sum(w);for(let j=0;j<n;j++){let i=draw(w);w[i]--;folds[(j+k)%5][i][k]++}}
let rows=[],observed={};
for(let method of ['Raw','Weight','ROS','RUS']){
 const cv=folds.map(f=>fit(train.map((r,i)=>r.map((n,k)=>n-f[i][k])),method));
 for(let [model,s] of Object.entries(fit(train,method))){
 let tests=cv.map((a,i)=>score(a[model],folds[i]));
 rows.push({model,method,cvAUC:sum(tests.map(x=>x.auc))/5,s,...score(s,test),folds:tests})}}
let xgb=thresholds.map(r=>{let tp=r.Flag*1000-r.FP1000,tn=(1-r.Flag)*1000-r.FN1000;
 let q=metric(tn,r.FP1000,r.FN1000,tp);
 if(Math.abs(q.rec-r.Sens)>1e-7||Math.abs(q.spec-r.Spec)>1e-7||Math.abs(q.ppv-r.PPV)>1e-7)throw Error('mismatch');
 return {net1000:tp-r.FP1000*r.Cut/(1-r.Cut),all1000:(tp+r.FN1000)-(1000-tp-r.FN1000)*r.Cut/(1-r.Cut),cohort:r.Cohort,cut:r.Cut,...q}});
console.log(JSON.stringify({train,test,rows,xgb,observed},null,2));

