const fs = require('fs');
const path = require('path');

const html = fs.readFileSync(path.join(__dirname, 'network_topology.html'), 'utf8');
const s1 = html.indexOf('<script>', 100) + 8;
const s2 = html.lastIndexOf('</script>');
const js = html.substring(s1, s2);

// Replace data with stub
const stub = js.replace(/const NET_DATA\s*=\s*\{[\s\S]*?\}\]\};/, 'var NET_DATA={nodes:[],edges:[]};');

try {
    new Function('vis', stub);
    console.log('ALL JS SYNTAX OK!');
} catch(e) {
    console.log('ERROR:', e.message);

    // Find error line
    const lines = stub.split('\n');
    let acc = '';
    for (let i = 0; i < lines.length; i++) {
        acc += lines[i] + '\n';
        try { new Function('vis', acc); } catch(e2) {
            if (e2.message !== 'Unexpected end of input') {
                if (!e2.message.includes('Unexpected end')) {
                    console.log('Error first appears at line', i+1);
                    console.log('Line:', lines[i].substring(0, 150));
                    if (lines[i-1]) console.log('Prev:', lines[i-1].substring(0, 150));
                    break;
                }
            }
        }
    }
}