// Dépôt d'une ressource pédagogique et relevé des en-têtes servis.
//
// Le bouton « Ajouter une ressource partagée » ouvre le sélecteur de fichiers natif : c'est ce que
// l'outillage de navigation classique ne sait pas capter. Playwright intercepte cet événement
// (`filechooser`), ce qui permet de déposer un fichier sans forger aucune requête.
//
// Usage :
//   HTL_USER=ALVAREZ HTL_PASS='...' HTL_PIN=9999 node depot.mjs --dry
//   HTL_USER=ALVAREZ HTL_PASS='...' HTL_PIN=9999 node depot.mjs --live
//
// --dry  : dépose le fichier puis s'arrête et affiche le dialogue (aucun envoi)
// --live : remplit les champs, valide, puis relève les en-têtes de la ressource créée

import { chromium } from 'playwright-core';
import path from 'node:path';
import fs from 'node:fs';

const LIVE = process.argv.includes('--live');
const BASE = process.env.HTL_BASE || 'https://0000112p.index-education.net/pronote/professeur.html';
const USER = process.env.HTL_USER;
const PASS = process.env.HTL_PASS;
const PIN = process.env.HTL_PIN || '9999';
const POC = path.resolve(process.env.HTL_POC || '../../poc/htl-test-depot.html');
const PROFILE = path.resolve('.profile');

if (!USER || !PASS) {
  console.error('HTL_USER et HTL_PASS sont requis (ne pas les écrire dans le dépôt).');
  process.exit(2);
}
if (!fs.existsSync(POC)) {
  console.error('Fichier PoC introuvable :', POC);
  process.exit(2);
}

const log = (...a) => console.log('[depot]', ...a);

const dismissBlocks = async (page) => {
  for (let i = 0; i < 3; i++) {
    const veil = await page.locator('.BloquerInterface').count();
    if (!veil) return;
    const f = page.getByRole('button', { name: 'Fermer', exact: true });
    if (await f.count()) await f.first().click({ timeout: 3000 }).catch(() => {});
    await page.evaluate(() => document.querySelectorAll('.BloquerInterface').forEach((e) => e.remove()));
    await page.waitForTimeout(400);
  }
};

const ctx = await chromium.launchPersistentContext(PROFILE, {
  channel: 'chrome',
  headless: !process.argv.includes('--headed'),
  viewport: { width: 1400, height: 900 },
  acceptDownloads: true,
});
const page = ctx.pages()[0] || (await ctx.newPage());
page.setDefaultTimeout(15000);

const body = () => page.evaluate(() => document.body.innerText.replace(/\s+/g, ' '));

try {
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1500);

  // bandeau cookies : il pose un voile qui intercepte tous les clics
  const closeCookies = page.getByRole('button', { name: 'Fermer', exact: true });
  if (await closeCookies.count()) {
    await closeCookies.first().click().catch(() => {});
    await page.waitForTimeout(500);
  }
  await page.evaluate(() => document.querySelectorAll('.BloquerInterface').forEach((e) => e.remove()));

  // --- connexion
  if (await page.locator('#id_21').count()) {
    log('connexion');
    await page.locator('#id_21').fill(USER);
    await page.locator('#id_22').fill(PASS);
    await page.getByRole('button', { name: 'Se connecter' }).click();
    await page.waitForTimeout(3500);
  }

  // --- PIN éventuel
  if ((await body()).includes('Mon code PIN')) {
    log('PIN demandé');
    for (const d of PIN.slice(0, 4)) {
      await page.getByRole('button', { name: d, exact: true }).click();
      await page.waitForTimeout(200);
    }
    const valider = page.getByRole('button', { name: 'Valider', exact: true });
    if (await valider.count()) await valider.click();
    await page.waitForTimeout(2500);
  }

  // --- appareil de confiance éventuel
  if ((await body()).includes("Enregistrer cet appareil")) {
    log('appareil non reconnu → enregistrement de test');
    const name = page.locator('[role=dialog] input[type=text]').first();
    if (await name.count()) await name.fill('Freebuff-depot');
    await page.getByRole('button', { name: 'Valider', exact: true }).last().click();
    await page.waitForTimeout(3500);
  }

  await dismissBlocks(page);
  const t0 = await page.title();
  log('page :', t0);
  if (!/accueil|professeur/i.test(t0)) throw new Error('connexion non aboutie : ' + t0);

  // --- navigation : Outils pédagogiques → Ressources pédagogiques → Ressources des enseignants
  if (!(await page.locator('div.label-menu_niveau0').count())) {
    await page.locator('button[aria-label*="menu" i]').first().click();
    await page.waitForTimeout(600);
  }
  const clickLabel = async (sel, txt) => {
    const el = page.locator(sel, { hasText: txt }).first();
    await el.click();
    await page.waitForTimeout(900);
  };
  await dismissBlocks(page);
  await clickLabel('div.label-menu_niveau0', 'Outils');
  await clickLabel('div.label-submenu', 'Ressources pédagogiques');
  await clickLabel('div.label-submenu', 'Ressources des enseignants');
  await page.waitForTimeout(1800);
  await dismissBlocks(page);
  log('page :', await page.title());

  // --- matière
  const combo = page.locator('[role=combobox]').first();
  if (await combo.count()) {
    await combo.click();
    await page.waitForTimeout(900);
    const opt = page.locator('[role=option]').filter({ hasText: /^ESPAGNOL/i }).first();
    if (await opt.count()) {
      await opt.click();
      await page.waitForTimeout(2200);
    }
  }

  // --- dépôt : le bouton ouvre le sélecteur natif, capté par l'événement filechooser
  const addBtn = page.getByRole('button', { name: 'Ajouter une ressource partagée' });
  log('bouton présent :', await addBtn.count());
  await addBtn.click();
  await page.waitForTimeout(1000);
  const fromDisk = page.getByText('Depuis mon poste', { exact: true });
  log('entrée « Depuis mon poste » :', await fromDisk.count());

  // Mécanisme réel, lu dans le bundle (`createInput`) : l'application fabrique un
  // <input type="file" style="display:none">, lie un handler `change`, le clique, puis le supprime
  // par un timer. Conséquence : ni `filechooser` ni un `input[type=file]` présent dans le DOM ne
  // permettent de poser le fichier — le premier n'est pas émis (le clic est fait par script), le
  // second a déjà disparu quand on le cherche. On intercepte donc le clic *du prototype* pour
  // injecter le fichier au moment exact où l'application le déclenche, puis laisser son propre
  // handler `change` faire le reste. Aucune requête n'est forgée : le flux applicatif est intact.
  const POC_TXT = fs.readFileSync(POC, 'utf8');
  await page.evaluate((html) => {
    window.__htl = { calls: [] };
    const orig = HTMLInputElement.prototype.click;
    HTMLInputElement.prototype.click = function () {
      if (this.type === 'file') {
        const dt = new DataTransfer();
        dt.items.add(new File([html], 'htl-test-depot.html', { type: 'text/html' }));
        this.files = dt.files;
        window.__htl.calls.push('injecte');
        setTimeout(() => this.dispatchEvent(new Event('change', { bubbles: true })), 60);
        return;
      }
      return orig.apply(this, arguments);
    };
  }, POC_TXT);

  let filed = false;
  page.once('filechooser', async (c) => {
    await c.setFiles(POC).catch(() => {});
    filed = true;
    log('sélecteur natif capté');
  });
  await fromDisk.first().click().catch((e) => log('clic menu :', e.message.slice(0, 60)));
  await page.waitForTimeout(2000);

  const hooks = await page.evaluate(() => (window.__htl ? window.__htl.calls.length : 0));
  if (hooks) {
    filed = true;
    log('fichier posé par interception du clic (input caché) :', hooks);
  }

  if (!filed) {
    const inputs = page.locator('input[type=file]');
    const n = await inputs.count();
    log('input[type=file] trouvés :', n);
    if (n) {
      await inputs.first().setInputFiles(POC);
      filed = true;
    }
  }
  log(filed ? 'fichier posé : ' + path.basename(POC) : 'fichier NON posé');
  await page.waitForTimeout(2500);

  const state = await page.evaluate(() => ({
    dialogs: [...document.querySelectorAll('[role=dialog], .Fenetre_Cadre')]
      .filter((e) => e.offsetParent !== null)
      .map((e) => e.innerText.replace(/\s+/g, ' ').slice(0, 400)),
    inputs: [...document.querySelectorAll('input,textarea')]
      .filter((e) => e.offsetParent !== null)
      .map((e) => ({ tag: e.tagName, type: e.type, ph: e.placeholder, val: (e.value || '').slice(0, 30) })),
    buttons: [...document.querySelectorAll('button')]
      .filter((e) => e.offsetParent !== null)
      .map((e) => (e.getAttribute('aria-label') || e.textContent).trim())
      .filter(Boolean)
      .slice(0, 20),
  }));
  log('état après dépôt :', JSON.stringify(state, null, 1).slice(0, 1800));

  if (!LIVE) {
    console.log('\n[depot] mode --dry : arrêt avant envoi.');
  } else {
    // remplissage minimal, puis validation
    const textarea = page.locator('[role=dialog] textarea, .Fenetre_Cadre textarea').first();
    if (await textarea.count()) await textarea.fill('Test HTL — ressource de test.');
    const text = page.locator('[role=dialog] input[type=text], .Fenetre_Cadre input[type=text]').first();
    if (await text.count()) await text.fill('HTL-test-depot');
    for (const name of ['Valider', 'Enregistrer', 'Déposer', 'Envoyer']) {
      const b = page.getByRole('button', { name, exact: true });
      if (await b.count()) {
        await b.first().click();
        log('validation via', name);
        break;
      }
    }
    await page.waitForTimeout(4000);
    const res = await page.evaluate(async () => {
      const a = [...document.querySelectorAll('a')].find((e) => /htl-test-depot|FichiersExternes/i.test(e.href || e.textContent));
      if (!a) return { found: false, body: document.body.innerText.replace(/\s+/g, ' ').slice(0, 300) };
      const r = await fetch(a.href, { credentials: 'include' });
      return {
        found: true,
        href: a.href,
        status: r.status,
        contentType: r.headers.get('content-type'),
        disposition: r.headers.get('content-disposition'),
        nosniff: r.headers.get('x-content-type-options'),
      };
    });
    console.log('\n[depot] RÉSULTAT', JSON.stringify(res, null, 1));
  }
  await page.screenshot({ path: 'etat-final.png', fullPage: false });
} catch (e) {
  console.error('[depot] ÉCHEC :', e.message);
  try {
    console.log('texte page :', (await body()).slice(0, 400));
    await page.screenshot({ path: 'echec.png', fullPage: false });
  } catch {}
  process.exitCode = 1;
} finally {
  await ctx.close();
}
