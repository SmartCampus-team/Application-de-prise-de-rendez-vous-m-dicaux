import { expect, test } from '@playwright/test'

import { connecter, verifierSansDebordement } from './outils.js'

test('médecin : agenda, vues Semaine et Jour (US18)', async ({ page }) => {
  await connecter(page, 'salma.benali@atlas-sante.test')
  await expect(page.getByRole('heading', { level: 1, name: 'Mon agenda' })).toBeVisible()
  const semaine = page.getByRole('button', { name: 'Semaine', exact: true })
  const jour = page.getByRole('button', { name: 'Jour', exact: true })
  await semaine.click()
  await expect(semaine).toHaveAttribute('aria-pressed', 'true')
  await expect(page.getByText('Pas de consultation').first()).toBeVisible()
  await verifierSansDebordement(page)
  await jour.click()
  await expect(jour).toHaveAttribute('aria-pressed', 'true')
  await verifierSansDebordement(page)
})

test('secrétariat : planning puis fiche patient (US21, US24)', async ({ page }) => {
  await connecter(page, 'secretaire@atlas-sante.test')
  await expect(page.getByRole('heading', { name: 'Dernières actions sur les rendez-vous' })).toBeVisible()
  await expect(page.getByText(/créneaux libres à venir/)).toBeVisible()
  await verifierSansDebordement(page)
  await page.getByRole('link', { name: 'Rechercher un patient' }).click()
  await page.getByRole('searchbox').fill('bennani')
  await page.getByRole('link', { name: 'Voir la fiche' }).first().click()
  await expect(page.getByRole('heading', { level: 1, name: 'Sara Bennani' })).toBeVisible()
  await expect(page.getByRole('heading', { name: /Historique/ })).toBeVisible()
  await verifierSansDebordement(page)
})

test('administrateur : comptes (US27)', async ({ page }) => {
  await connecter(page, 'admin@atlas-sante.test')
  await page.goto('/admin/comptes')
  await expect(page.getByRole('heading', { level: 1, name: 'Comptes' })).toBeVisible()
  await expect(page.getByText('(vous)')).toBeVisible()
  await verifierSansDebordement(page)
})
