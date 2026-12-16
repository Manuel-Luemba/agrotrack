const fs = require('fs');
const path = require('path');

function walk(dir) {
  let results = [];
  const list = fs.readdirSync(dir);
  list.forEach(file => {
    file = path.join(dir, file);
    const stat = fs.statSync(file);
    if (stat && stat.isDirectory() && !file.includes('node_modules') && !file.includes('.nuxt') && !file.includes('.output')) {
      results = results.concat(walk(file));
    } else if (file.endsWith('.vue') || file.endsWith('.ts')) {
      results.push(file);
    }
  });
  return results;
}

const files = walk('.');
files.forEach(f => {
  let c = fs.readFileSync(f, 'utf8');
  let nc = c.replace(/['"]\.\.\/shared\/composables\/useDatabase['"]/g, "'~/shared/composables/useDatabase'")
            .replace(/['"]\.\.\/\.\.\/shared\/composables\/useDatabase['"]/g, "'~/shared/composables/useDatabase'")
            .replace(/['"]\.\.\/\.\.\/\.\.\/shared\/composables\/useDatabase['"]/g, "'~/shared/composables/useDatabase'");
  if (c !== nc) {
    fs.writeFileSync(f, nc);
    console.log('Updated ' + f);
  }
});
