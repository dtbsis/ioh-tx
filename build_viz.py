import json

with open(r'c:\Users\auliyafisis\Documents\v2_ioh_tx\_data.js', 'r') as f:
    js_data = f.read()

html_part1 = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>IOH TX Network Weathermap - Lombok & NTB</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',Tahoma,sans-serif;background:#f0f0f0;color:#333}
#header{background:linear-gradient(135deg,#1b5e20,#2e7d32);padding:10px 20px;display:flex;justify-content:space-between;align-items:center;color:#fff}
#header h1{font-size:1.1em}
#header .sub{font-size:0.75em;opacity:0.8;margin-top:2px}
#controls{background:#fff;padding:6px 15px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;border-bottom:1px solid #ccc;font-size:0.75em}
#controls label{color:#555;font-weight:600}
#controls select,#controls input{border:1px solid #ccc;padding:3px 6px;border-radius:3px;font-size:0.85em}
.btn{background:#2e7d32;color:#fff;border:none;padding:4px 10px;border-radius:3px;cursor:pointer;font-size:0.8em}
.btn:hover{background:#1b5e20}
#main{display:flex;height:calc(100vh - 80px)}
#net{flex:1;background:#fff;border-right:1px solid #ccc}
#sidebar{width:300px;background:#fafafa;overflow-y:auto;padding:10px;font-size:0.8em}
.card{background:#fff;border:1px solid #ddd;border-radius:4px;padding:8px;margin-bottom:8px}
.card h3{font-size:0.85em;color:#2e7d32;margin-bottom:5px;border-bottom:1px solid #eee;padding-bottom:3px}
.sr{display:flex;justify-content:space-between;padding:2px 0}
.sv{font-weight:700;color:#1b5e20}
#info{display:none}
#info h3{color:#1565c0;border-bottom:1px solid #1565c0}
#info .d{padding:1px 0}
#info .d span:first-child{color:#666;font-weight:600}
.cong-item{padding:3px 2px;border-bottom:1px solid #eee;cursor:pointer}
.cong-item:hover{background:#e8f5e9}
.badge{display:inline-block;padding:1px 5px;border-radius:3px;font-size:0.7em;font-weight:700;color:#fff}
.scale-bar{display:flex;height:16px;border-radius:3px;overflow:hidden;margin:4px 0}
.scale-bar div{flex:1;text-align:center;font-size:0.6em;line-height:16px;color:#fff;font-weight:700}
</style>
</head>
<body>
<div id="header">
 <div><h1>IOH TX Network Weathermap - MW Link Monitoring</h1><div class="sub">Transport Planning | Lombok & NTB Region | CW44 2025</div></div>
 <div style="font-size:0.75em;opacity:0.8" id="hstats"></div>
</div>
<div id="controls">
 <label>MC Cluster:</label><select id="f-mc"><option value="all">All MC</option></select>
 <label>Kabupaten:</label><select id="f-kab"><option value="all">All</option></select>
 <label>Link:</label><select id="f-lt"><option value="all">All</option><option value="Last Mile">Last Mile</option><option value="Intermediate">Intermediate</option></select>
 <label>Util:</label><select id="f-ut"><option value="0">All</option><option value="25">&gt;25%</option><option value="50">&gt;50%</option><option value="70">&gt;70%</option><option value="80">&gt;80%</option></select>
 <label>Search:</label><input id="search" style="width:140px" placeholder="Site ID / name...">
 <button class="btn" onclick="resetAll()">Reset</button>
 <button class="btn" id="btn-phys" onclick="togglePhys()">Freeze</button>
 <button class="btn" onclick="network.fit({animation:true})">Fit</button>
</div>
<div id="main">
 <div id="net"></div>
 <div id="sidebar">
  <div class="card" id="info"></div>
  <div class="card">
   <h3>Cacti Utilization Scale</h3>
   <div class="scale-bar">
    <div style="background:#ccc">0%</div>
    <div style="background:#00cc00">1-25%</div>
    <div style="background:#0000ff">25-50%</div>
    <div style="background:#ffff00;color:#333">50-75%</div>
    <div style="background:#ff8800">75-90%</div>
    <div style="background:#ff0000">90%+</div>
   </div>
  </div>
  <div class="card">
   <h3>Network Summary</h3>
   <div class="sr"><span>Nodes</span><span class="sv" id="sn">-</span></div>
   <div class="sr"><span>Links</span><span class="sv" id="sl">-</span></div>
   <div class="sr"><span>Clusters</span><span class="sv" id="sc">-</span></div>
   <div class="sr"><span>Hub Nodes (3+)</span><span class="sv" id="sh">-</span></div>
   <div class="sr"><span>Last Mile / Intermediate</span><span class="sv" id="sli">-</span></div>
   <div class="sr"><span>Avg Utilization</span><span class="sv" id="sau">-</span></div>
   <div class="sr"><span>Links &gt;70%</span><span class="sv" id="s70">-</span></div>
   <div class="sr"><span>Links &gt;90%</span><span class="sv" id="s90">-</span></div>
  </div>
  <div class="card">
   <h3>Top Congested Links (Cacti Red/Orange)</h3>
   <div id="cong" style="max-height:250px;overflow-y:auto"></div>
  </div>
  <div class="card">
   <h3>Hub Nodes</h3>
   <div id="hubs" style="max-height:200px;overflow-y:auto"></div>
  </div>
  <div class="card">
   <h3>Legend</h3>
   <div style="font-size:0.8em;padding:2px 0"><span style="display:inline-block;width:12px;height:12px;background:#2e7d32;border:2px solid #1b5e20;border-radius:2px;vertical-align:middle"></span> Hub Node (3+ links)</div>
   <div style="font-size:0.8em;padding:2px 0"><span style="display:inline-block;width:12px;height:12px;background:#a5d6a7;border:1px solid #66bb6a;border-radius:2px;vertical-align:middle"></span> Leaf Node</div>
   <div style="font-size:0.8em;padding:2px 0"><span style="display:inline-block;width:12px;height:12px;background:#9e9e9e;border:1px solid #757575;border-radius:2px;vertical-align:middle"></span> No ETH data</div>
   <div style="font-size:0.8em;padding:2px 0;margin-top:4px">Solid line = Last Mile | Dashed = Intermediate</div>
   <div style="font-size:0.8em;padding:2px 0">Arrow direction = traffic flow (src &rarr; dst)</div>
  </div>
 </div>
</div>
<script>
"""

html_part2 = r"""
function cactiColor(util) {
 if (util <= 0) return '#cccccc';
 if (util <= 25) return '#00cc00';
 if (util <= 50) return '#0000ff';
 if (util <= 75) return '#ffff00';
 if (util <= 90) return '#ff8800';
 return '#ff0000';
}
function cactiWidth(util) {
 if (util <= 0) return 2;
 if (util <= 25) return 3;
 if (util <= 50) return 4;
 if (util <= 75) return 5;
 if (util <= 90) return 7;
 return 9;
}
function cactiLabel(util) { return util > 0 ? util.toFixed(1) + '%' : ''; }
function cactiTextColor(util) {
 return '#333333';
}

var network, nodesDS, edgesDS, allN=[], allE=[], physOn=true;

function init(){
 var data = NET_DATA;
 var kabs=new Set(), mcs=new Set();

 allN = data.nodes.map(function(n){
  kabs.add(n.kabupaten); mcs.add(n.mc);
  var isHub = n.connections >= 3;
  var hasData = n.has_eth_data;
  var bgColor = !hasData ? '#9e9e9e' : isHub ? '#2e7d32' : '#a5d6a7';
  var borderColor = !hasData ? '#757575' : isHub ? '#1b5e20' : '#66bb6a';
  var fontColor = isHub ? '#fff' : '#1b5e20';
  var sz = n.connections >= 5 ? 35 : n.connections >= 3 ? 28 : n.connections >= 2 ? 22 : 16;

  return {
   id: n.id,
   label: n.id.replace(/^18/, ''),
   shape: 'box',
   x: n.x, y: n.y, fixed: {x: true, y: true},
   color: {background: bgColor, border: borderColor, highlight: {background: '#fff', border: '#1565c0'}, hover: {background: '#e8f5e9', border: '#1b5e20'}},
   size: sz,
   borderWidth: isHub ? 3 : 1,
   borderWidthSelected: 4,
   font: {color: fontColor, size: isHub ? 11 : 9, face: 'Consolas, monospace', bold: isHub ? {color: fontColor, size: 12} : undefined},
   margin: {top: 4, bottom: 4, left: 6, right: 6},
   shadow: isHub ? {enabled: true, color: 'rgba(0,0,0,0.3)', size: 5, x: 2, y: 2} : false,
   _d: n
  };
 });

 // Detect parallel edges and assign different roundness
 var edgePairCount = {};
 data.edges.forEach(function(e){
  var key = [e.fr, e.to].sort().join('|');
  edgePairCount[key] = (edgePairCount[key] || 0) + 1;
 });
 var edgePairIdx = {};

 allE = data.edges.map(function(e, i){
  mcs.add(e.mc); kabs.add(e.kb);
  var u = e.ut || 0;
  var ec = cactiColor(u);
  var w = cactiWidth(u);
  var dash = e.lc === 'Intermediate';

  // Spread parallel edges
  var key = [e.fr, e.to].sort().join('|');
  var pairTotal = edgePairCount[key] || 1;
  edgePairIdx[key] = (edgePairIdx[key] || 0) + 1;
  var pairNum = edgePairIdx[key];
  var smoothType, roundness;
  if (pairTotal === 1) {
   smoothType = 'continuous';
   roundness = 0;
  } else {
   smoothType = pairNum % 2 === 0 ? 'curvedCW' : 'curvedCCW';
   roundness = 0.2 + (Math.floor((pairNum - 1) / 2)) * 0.15;
  }

  return {
   id: 'e' + i,
   from: e.fr,
   to: e.to,
   label: cactiLabel(u),
   color: {color: ec, highlight: ec, hover: ec},
   width: w,
   dashes: dash ? [10, 5] : false,
   arrows: {to: {enabled: true, scaleFactor: 0.5, type: 'arrow'}},
   smooth: {type: smoothType, roundness: roundness},
   font: {
    color: '#333',
    size: 11,
    face: 'Arial Black, Arial',
    strokeWidth: 4,
    strokeColor: '#ffffff',
    background: 'rgba(255,255,255,0.85)',
    align: 'middle'
   },
   chosen: {
    edge: function(values) { values.width = w + 3; values.shadow = true; values.shadowColor = 'rgba(0,0,0,0.5)'; values.shadowSize = 10; }
   },
   _d: e
  };
 });

 var ks = document.getElementById('f-kab');
 Array.from(kabs).filter(function(k){return k && k !== 'N/A' && k !== '-'}).sort().forEach(function(k){
  var o = document.createElement('option'); o.value = k; o.textContent = k; ks.appendChild(o);
 });
 var ms = document.getElementById('f-mc');
 Array.from(mcs).filter(function(m){return m && m !== 'N/A' && m !== '-'}).sort().forEach(function(m){
  var o = document.createElement('option'); o.value = m; o.textContent = m.replace('MC-',''); ms.appendChild(o);
 });

 renderNetwork();
}

function renderNetwork(){
 nodesDS = new vis.DataSet(allN);
 edgesDS = new vis.DataSet(allE);

 network = new vis.Network(document.getElementById('net'), {nodes: nodesDS, edges: edgesDS}, {
  nodes: {shape: 'box', margin: 5},
  edges: {
   smooth: {type: 'continuous'},
   font: {size: 10, align: 'middle'},
   arrows: {to: {enabled: true, scaleFactor: 0.5}}
  },
  physics: {enabled: false},
  interaction: {hover: true, tooltipDelay: 100, zoomView: true, dragView: true, navigationButtons: true}
 });
 physOn = false;
 document.getElementById('btn-phys').textContent = 'Unfreeze';

 network.on('click', function(p){
  if (p.nodes.length > 0) showNode(p.nodes[0]);
  else if (p.edges.length > 0) showEdge(p.edges[0]);
  else document.getElementById('info').style.display = 'none';
 });

 updateStats();
 document.getElementById('hstats').innerHTML = allN.length + ' Nodes | ' + allE.length + ' Links | Cacti Weathermap Style';
}

function showNode(nid){
 var nd = allN.find(function(n){return n.id === nid}); if(!nd) return;
 var n = nd._d;
 var connE = allE.filter(function(e){return e.from === nid || e.to === nid});
 var role = n.connections >= 4 ? 'HUB' : n.connections >= 2 ? 'Branch' : 'Leaf';
 var roleColor = n.connections >= 4 ? '#ff0000' : n.connections >= 2 ? '#ff8800' : '#00cc00';

 var h = '<h3>' + n.id + ' <span class="badge" style="background:' + roleColor + '">' + role + ' (' + n.connections + ')</span></h3>';
 h += '<div class="d"><span>Site: </span>' + n.sitename + '</div>';
 h += '<div class="d"><span>MC: </span>' + n.mc + '</div>';
 h += '<div class="d"><span>Kabupaten: </span>' + n.kabupaten + '</div>';
 h += '<div class="d"><span>Vendor: </span>' + n.vendor + '</div>';
 if (n.has_eth_data) {
  h += '<div class="d"><span>BW Config: </span>' + n.bw_config + '</div>';
  h += '<div class="d"><span>ETH Peak: </span>' + (n.eth_peak || '-') + ' Mbps</div>';
  h += '<div class="d"><span>ETH Avg: </span>' + (n.eth_avg || '-') + ' Mbps</div>';
 } else {
  h += '<div class="d" style="color:#f44336">No ETH data</div>';
 }

 h += '<div style="margin-top:5px;font-weight:600;color:#2e7d32">Links (' + connE.length + '):</div>';
 connE.sort(function(a,b){return (b._d.ut||0) - (a._d.ut||0)}).forEach(function(e){
  var d = e._d;
  var peer = e.from === nid ? e.to : e.from;
  var uc = cactiColor(d.ut);
  var dir = e.from === nid ? '&rarr;' : '&larr;';
  h += '<div class="cong-item" onclick="network.focus(\x27' + peer + '\x27,{scale:1.5,animation:true})">';
  h += '<span style="display:inline-block;width:10px;height:10px;background:' + uc + ';border-radius:2px;margin-right:4px"></span>';
  h += dir + ' <b>' + peer + '</b> ';
  h += '<span style="color:' + uc + ';font-weight:700">' + d.ut + '%</span> ';
  h += '(' + d.cap + '/' + d.thp + ' Mbps) <span style="color:#999">' + d.lc + '</span></div>';
 });
 var el = document.getElementById('info'); el.innerHTML = h; el.style.display = 'block';
}

function showEdge(eid){
 var ed = allE.find(function(e){return e.id === eid}); if(!ed) return;
 var e = ed._d;
 var uc = cactiColor(e.ut);
 var statusText = e.ut >= 90 ? 'CRITICAL' : e.ut >= 75 ? 'WARNING' : e.ut >= 50 ? 'MODERATE' : 'NORMAL';
 var statusBg = e.ut >= 90 ? '#ff0000' : e.ut >= 75 ? '#ff8800' : e.ut >= 50 ? '#ffff00' : '#00cc00';
 var statusFg = (e.ut >= 50 && e.ut < 75) ? '#333' : '#fff';

 var h = '<h3>' + e.lid + '</h3>';
 h += '<div class="d"><span>Type: </span>' + e.lc + '</div>';
 h += '<div class="d"><span>From: </span>' + e.fr + '</div>';
 h += '<div class="d"><span>To: </span>' + e.to + '</div>';
 h += '<div class="d"><span>Vendor: </span>' + e.v + '</div>';
 h += '<div class="d"><span>MC: </span>' + e.mc + '</div>';
 h += '<div class="d"><span>Kabupaten: </span>' + e.kb + '</div>';
 h += '<div style="margin:6px 0;padding:8px;background:' + uc + ';color:' + (e.ut > 50 && e.ut <= 75 ? '#333' : '#fff') + ';border-radius:4px;text-align:center">';
 h += '<div style="font-size:1.5em;font-weight:700">' + e.ut + '%</div>';
 h += '<div style="font-size:0.8em">' + e.thp + ' / ' + e.cap + ' Mbps</div>';
 h += '</div>';
 h += '<div class="d"><span>Status: </span><span class="badge" style="background:' + statusBg + ';color:' + statusFg + '">' + statusText + '</span></div>';
 h += '<div class="d"><span>Trend: </span>' + e.ct + '</div>';
 var el = document.getElementById('info'); el.innerHTML = h; el.style.display = 'block';
}

function applyFilters(){
 var mc = document.getElementById('f-mc').value;
 var kab = document.getElementById('f-kab').value;
 var lt = document.getElementById('f-lt').value;
 var ut = parseInt(document.getElementById('f-ut').value);
 var q = document.getElementById('search').value.toLowerCase();

 var fEdges = allE.filter(function(e){
  var d = e._d;
  if (mc !== 'all' && d.mc !== mc) return false;
  if (kab !== 'all' && d.kb !== kab) return false;
  if (lt !== 'all' && d.lc !== lt) return false;
  if (ut > 0 && d.ut < ut) return false;
  return true;
 });

 var nodeIds = new Set();
 fEdges.forEach(function(e){ nodeIds.add(e.from); nodeIds.add(e.to); });
 var fNodes = allN.filter(function(n){ return nodeIds.has(n.id); });

 if (q) {
  var matchN = allN.filter(function(n){ return n.id.toLowerCase().indexOf(q) >= 0 || (n._d.sitename || '').toLowerCase().indexOf(q) >= 0; });
  if (matchN.length > 0) {
   var sids = new Set(matchN.map(function(n){ return n.id; }));
   var cE = allE.filter(function(e){ return sids.has(e.from) || sids.has(e.to); });
   cE.forEach(function(e){ sids.add(e.from); sids.add(e.to); });
   fNodes = allN.filter(function(n){ return sids.has(n.id); });
   fEdges = allE.filter(function(e){ return sids.has(e.from) && sids.has(e.to); });
  }
 }

 nodesDS.clear(); edgesDS.clear();
 nodesDS.add(fNodes); edgesDS.add(fEdges);
 updateStats();
 network.fit({animation: true});
}

function resetAll(){
 document.getElementById('f-mc').value = 'all';
 document.getElementById('f-kab').value = 'all';
 document.getElementById('f-lt').value = 'all';
 document.getElementById('f-ut').value = '0';
 document.getElementById('search').value = '';
 nodesDS.clear(); edgesDS.clear();
 nodesDS.add(allN); edgesDS.add(allE);
 updateStats();
 network.fit({animation: true});
}

function togglePhys(){
 physOn = !physOn;
 network.setOptions({physics: {enabled: physOn}});
 document.getElementById('btn-phys').textContent = physOn ? 'Freeze' : 'Unfreeze';
}

function updateStats(){
 var vn = nodesDS.get(), ve = edgesDS.get();
 document.getElementById('sn').textContent = vn.length;
 document.getElementById('sl').textContent = ve.length;

 var adj = {};
 ve.forEach(function(e){
  if(!adj[e.from]) adj[e.from] = new Set();
  if(!adj[e.to]) adj[e.to] = new Set();
  adj[e.from].add(e.to); adj[e.to].add(e.from);
 });
 var vis2 = new Set(); var cc = 0;
 vn.forEach(function(n){
  if(!vis2.has(n.id)){
   cc++; var q = [n.id];
   while(q.length){ var c = q.pop(); if(vis2.has(c)) continue; vis2.add(c); if(adj[c]) adj[c].forEach(function(nb){ if(!vis2.has(nb)) q.push(nb); }); }
  }
 });
 document.getElementById('sc').textContent = cc;
 document.getElementById('sh').textContent = vn.filter(function(n){ return n._d.connections >= 3; }).length;

 var lm = ve.filter(function(e){ return e._d.lc === 'Last Mile'; }).length;
 var im = ve.filter(function(e){ return e._d.lc === 'Intermediate'; }).length;
 document.getElementById('sli').textContent = lm + ' / ' + im;

 var us = ve.map(function(e){ return e._d.ut; }).filter(function(u){ return u > 0; });
 document.getElementById('sau').textContent = us.length ? (us.reduce(function(a,b){ return a+b; }, 0) / us.length).toFixed(1) + '%' : '-';
 document.getElementById('s70').textContent = ve.filter(function(e){ return e._d.ut > 70; }).length;
 document.getElementById('s90').textContent = ve.filter(function(e){ return e._d.ut > 90; }).length;

 var cong = ve.filter(function(e){ return e._d.ut > 40; }).sort(function(a,b){ return b._d.ut - a._d.ut; });
 var ch = '';
 cong.slice(0, 30).forEach(function(e){
  var d = e._d; var uc = cactiColor(d.ut);
  ch += '<div class="cong-item" onclick="network.focus(\x27' + e.from + '\x27,{scale:1.5,animation:true});showEdge(\x27' + e.id + '\x27)">';
  ch += '<span style="display:inline-block;width:8px;height:8px;background:' + uc + ';border-radius:1px;margin-right:3px"></span>';
  ch += '<b>' + d.ut + '%</b> ' + d.lid + ' <span style="color:#999">(' + d.lc + ')</span></div>';
 });
 document.getElementById('cong').innerHTML = ch || '<div style="color:#999">No congested links</div>';

 var hl = vn.filter(function(n){ return n._d.connections >= 3; }).sort(function(a,b){ return b._d.connections - a._d.connections; });
 var hh = '';
 hl.forEach(function(n){
  var d = n._d;
  hh += '<div class="cong-item" onclick="network.focus(\x27' + n.id + '\x27,{scale:2,animation:true});showNode(\x27' + n.id + '\x27)">';
  hh += '<b>' + d.connections + '</b> ' + d.id + ' <span style="color:#999">' + d.sitename + '</span></div>';
 });
 document.getElementById('hubs').innerHTML = hh || '<div style="color:#999">None</div>';
}

document.getElementById('f-mc').onchange = applyFilters;
document.getElementById('f-kab').onchange = applyFilters;
document.getElementById('f-lt').onchange = applyFilters;
document.getElementById('f-ut').onchange = applyFilters;
var _st; document.getElementById('search').oninput = function(){ clearTimeout(_st); _st = setTimeout(applyFilters, 300); };

init();
"""

html_part3 = "</script>\n</body>\n</html>"

# Assemble
full_html = html_part1 + js_data + "\n" + html_part2 + html_part3

with open(r'c:\Users\auliyafisis\Documents\v2_ioh_tx\network_topology.html', 'w', encoding='utf-8') as f:
    f.write(full_html)

print(f"Done! HTML size: {len(full_html)} chars")