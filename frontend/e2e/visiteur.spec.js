import { expect, test } from '@playwright/test'

import { verifierSansDebordement } from './outils.js'

test('rechercher un médecin par nom et voir ses créneaux (US07, US09)', async ({ page }) => {
  await page.goto('/medecins?q=benali')
  const carte = page.getByRole('link', { name: /Salma Benali/ }).first()
  await expect(carte).toBeVisible()
  await carte.click()
  await expect(page.getByRole('heading', { level: 1, name: /Salma Benali/ })).toBeVisible()
  const creneaux = page.getByRole('button', { name: /^\d{2}:\d{2}$/ })
  const prochainJour = page.getByRole('button', { name: 'Prochain jour disponible' })
  await expect(creneaux.first().or(prochainJour)).toBeVisible()
  await verifierSansDebordement(page)
})

test('recherche sans accents ni majuscules (US07)', async ({ page }) => {
  await page.goto('/medecins?q=B%C3%89NALI')
  await expect(page.getByRole('link', { name: /Salma Benali/ }).first()).toBeVisible()
})

test('page introuvable', async ({ page }) => {
  await page.goto('/cette-page-n-existe-pas')
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
  await verifierSansDebordement(page)
})
