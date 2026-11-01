// Balayage en lecture seule des ressources pédagogiques : relève les en-têtes servis.
//
// Objectif : trouver un fichier .html/.svg déjà déposé et vérifier s'il est servi en text/html
// SANS Content-Disposition. Aucune écriture, aucun dépôt, aucune modification.
//
// Le profil persistant .profile contient un appareil de confiance : la reconnexion ne demande que
// le PIN (c'est le constat R8). Si le formulaire de mot de passe réapparaît, le script s'arrête.
//
// Usage :
//   HTL_PIN=9999 node scan-ressources.mjs
//   HTL_USER=ALVAREZ HTL_PASS='...' HTL_PIN=9999 node scan-ressources.mjs   # si session expirée

import { chromium } from 'playwright-core';
import path from 'node:path';

const BASE = process.env.HTL_BASE || 'https://0000112p.index-education.net/pronote/professeur.html';
const USER = process.env.HTL_USER;
const PASS = process.env.HTL_PASS;
const PIN = process.env.HTL_PIN || '9999';
const PROFILE = path.resolve('.profile');

const log = (...a) => console.log('[scan]', ...a);
const body = (page) => page.evaluate(() => document.body.innerText.replace(/\s+/g, ' '));

const clearVeils = async (page) => {
  for (let i = 0; i < 3; i++) {
    if (!(await page.locator('.BloquerInterface').count())) return;
    const f = page.getByRole('button', { name: 'Fermer', exact: true });
    if (await f.count()) await f.first().click({ timeout: 3000 }).catch(() => {});
    await page.evaluate(() => document.querySelectorAll('.BloquerInterface').forEach((e) => e.remove()));
    await page.waitForTimeout(300);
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

const lines = [];
try {
  await page.goto(BASE, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1800);
  const ck = page.getByRole('button', { name: 'Fermer', exact: true });
  if (await ck.count()) await ck.first().click().catch(() => {});
  await clearVeils(page);
  log('après chargement :', (await page.title()).slice(0, 60));

  if (await page.locator('#id_21').count()) {
    if (!USER || !PASS) {
      throw new Error('session absente : reconnexion par mot de passe nécessaire (HTL_USER/HTL_PASS)');
    }
    log('reconnexion par mot de passe');
    await page.locator('#id_21').fill(USER);
    await page.locator('#id_22').fill(PASS);
    await page.getByRole('button', { name: 'Se connecter' }).click();
    await page.waitForTimeout(3500);
  }

  if ((await body(page)).includes('Mon code PIN')) {
    log('PIN demandé — saisie du code de test');
    for (const d of PIN.slice(0, 4)) {
      await page.getByRole('button', { name: d, exact: true }).click().catch(() => {});
      await page.waitForTimeout(180);
    }
    const v = page.getByRole('button', { name: 'Valider', exact: true });
    if (await v.count()) await v.click();
    await page.waitForTimeout(2500);
  }
  await clearVeils(page);
  log('page :', await page.title());
  if (!/professeur/i.test(await page.title())) throw new Error('session non ouverte : ' + (await page.title()));

  if (!(await page.locator('div.label-menu_niveau0').count())) {
    await page.locator('button[aria-label*="menu" i]').first().click();
    await page.waitForTimeout(600);
  }
  const clickLabel = async (sel, txt) => {
    const el = page.locator(sel, { hasText: txt }).first();
    await el.click();
    await page.waitForTimeout(900);
  };
  await clearVeils(page);
  await clickLabel('div.label-menu_niveau0', 'Outils');
  await clickLabel('div.label-submenu', 'Ressources pédagogiques');
  await clickLabel('div.label-submenu', 'Ressources des enseignants');
  await page.waitForTimeout(1800);
  await clearVeils(page);
  log('page :', await page.title());

  const collect = () =>
    page.evaluate(() =>
      [...document.querySelectorAll('a[href]')]
        .map((a) => ({ href: a.href, text: (a.textContent || '').trim().slice(0, 80) }))
        .filter((x) => /FichiersExternes|fichierurlpublique/i.test(x.href))
    );

  // --- balayage de toutes les matières proposées
  const combo = page.locator('[role=combobox]').first();
  let matieres = [];
  if (await combo.count()) {
    await combo.click();
    await page.waitForTimeout(800);
    matieres = await page.evaluate(() =>
      [...document.querySelectorAll('[role=option]')].map((o) => (o.textContent || '').trim()).filter(Boolean)
    );
    log('matières :', matieres.join(' | '));
    await page.keyboard.press('Escape').catch(() => {});
  }

  const seen = new Map();
  const scanCurrent = async (label) => {
    const links = await collect();
    for (const l of links) if (!seen.has(l.href)) seen.set(l.href, { ...l, matiere: label });
  };

  await scanCurrent('(liste initiale)');

  for (const m of matieres) {
    const c = page.locator('[role=combobox]').first();
    if (!(await c.count())) break;
    await c.click();
    await page.waitForTimeout(500);
    const opt = page.locator('[role=option]').filter({ hasText: m }).first();
    if (!(await opt.count())) continue;
    await opt.click();
    await page.waitForTimeout(1500);
    await clearVeils(page);
    await scanCurrent(m);
  }

  log('liens de fichiers distincts :', seen.size);
  for (const [href, v] of seen) log('  -', v.matiere, '|', v.text, '|', href.slice(0, 130));

  // --- relève des en-têtes, une requête à la fois (le nonce n'est pas concerné ici)
  const rows = [];
  for (const [href, v] of seen) {
    try {
      const r = await page.request.get(href, { maxRedirects: 0 });
      const h = r.headers();
      rows.push({
        nom: decodeURIComponent(href.split('/').pop().split('?')[0]).slice(0, 60),
        statut: r.status(),
        type: h['content-type'] || '(absent)',
        disposition: h['content-disposition'] || '(absente)',
        nosniff: h['x-content-type-options'] || '(absent)',
        taille: (await r.body()).length,
        matiere: v.matiere,
      });
    } catch (e) {
      rows.push({ nom: href.slice(-40), statut: 'ERR', type: e.message.slice(0, 40) });
    }
  }

  console.log('\n=== EN-TÊTES DES RESSOURCES SERVIES ===');
  for (const r of rows) {
    console.log(
      `${String(r.statut).padEnd(4)} ${String(r.taille ?? '').padEnd(9)} ${String(r.type).padEnd(34)} ` +
        `dispo=${String(r.disposition).padEnd(12)} nosniff=${String(r.nosniff).padEnd(8)} ${r.nom}`
    );
  }
  const dangereux = rows.filter((r) => /text\/html|image\/svg/i.test(r.type) && /absente/i.test(String(r.disposition)));
  console.log('\nHTML/SVG servis SANS Content-Disposition :', dangereux.length);
  for (const r of dangereux) console.log('  !!', JSON.stringify(r));
} catch (e) {
  console.error('[scan] ÉCHEC :', e.message);
  try {
    console.log('texte page :', (await body(page)).slice(0, 300));
    await page.screenshot({ path: 'scan-echec.png' });
  } catch {}
  process.exitCode = 1;
} finally {
  await ctx.close();
}
