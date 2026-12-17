// Set the Windows exe icon + version metadata in pure JS (no wine needed).
const fs = require('node:fs');
const { NtExecutable, NtExecutableResource, Resource, Data } = require('resedit');

const exePath = process.argv[2];
const icoPath = process.argv[3];
const exe = NtExecutable.from(fs.readFileSync(exePath), { ignoreCert: true });
const res = NtExecutableResource.from(exe);

const iconFile = Data.IconFile.from(fs.readFileSync(icoPath));
Resource.IconGroupEntry.replaceIconsForResource(
  res.entries, 1, 1033, iconFile.icons.map((i) => i.data)
);

const vi = Resource.VersionInfo.fromEntries(res.entries)[0];
vi.setStringValues({ lang: 1033, codepage: 1200 }, {
  CompanyName: 'xsynth48',
  FileDescription: 'Tiana - ChatGPT, Claude, Gemini, Grok, DeepSeek et Telegram',
  FileVersion: '1.0.2',
  InternalName: 'Tiana',
  LegalCopyright: 'MIT',
  OriginalFilename: 'Tiana.exe',
  ProductName: 'Tiana',
  ProductVersion: '1.0.2'
});
vi.outputToResourceEntries(res.entries);
res.outputResource(exe);
fs.writeFileSync(exePath, Buffer.from(exe.generate()));
console.log('patched', exePath, fs.statSync(exePath).size);
