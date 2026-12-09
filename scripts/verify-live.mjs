import assert from 'node:assert/strict';
const contract=await fetch('https://instockfetch.com/api/v1/openapi.json',{signal:AbortSignal.timeout(20000)});
assert.equal(contract.status,200);const spec=await contract.json();
for(const path of ['/v1/search','/v1/product/{tcin}','/v1/availability/{tcin}','/v1/stores','/usage','/requests'])assert.ok(spec.paths[path]?.get,path);
const response=await fetch('https://instockfetch.com/v1/search?q=lego&limit=1',{signal:AbortSignal.timeout(65000),redirect:'error'});
assert.equal(response.status,401);assert.equal(response.headers.get('x-instockfetch-usage-units'),'0');
console.log('Public contract and unauthenticated REST rejection verified; zero charged requests.');
