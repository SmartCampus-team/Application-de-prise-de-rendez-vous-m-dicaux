import { expect, test } from '@playwright/test'

import { connecter, verifierSansDebordement } from './outils.js'

// Réserve puis annule : le test peut être relancé sans recharger les données (RG09 libère le créneau).
test('réserver puis annuler un rendez-vous (US10, US12, US13, US15)', async ({ page }) => {
  await connecter(page, 'imane.kettani@atlas-sante.test')
  await page.goto('/medecins?q=berrada')
  await page.getByRole('link', { name: /Omar Berrada/ }).first().click()

  const creneaux = page.getByRole('button', { name: /^\d{2}:\d{2}$/ })
  const prochainJour = page.getByRole('button', { name: 'Prochain jour disponible' })
  await expect(creneaux.first().or(prochainJour)).toBeVisible()
  if (await prochainJour.isVisible()) await prochainJour.click()
  await creneaux.first().click()
  await page.getByRole('button', { name: 'Continuer' }).click()

  await page.locator('#motif').fill('Contrôle de tension (test de bout en bout)')
  await verifierSansDebordement(page)
  await page.getByRole('button', { name: 'Confirmer le rendez-vous' }).click()
  await expect(page.getByRole('heading', { name: 'Réservation confirmée' })).toBeVisible()

  await page.goto('/mes-rendez-vous')
  const carte = page.locator('article', { hasText: 'Omar Berrada' })
  await expect(carte).toBeVisible()
  await verifierSansDebordement(page)
  await carte.getByRole('button', { name: 'Annuler' }).click()
  await page.getByRole('button', { name: 'Oui, annuler le rendez-vous' }).click()
  await expect(page.getByRole('heading', { name: 'Rendez-vous annulé' })).toBeVisible()
})
