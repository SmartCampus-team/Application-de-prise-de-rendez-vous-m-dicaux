import { expect } from '@playwright/test'

export const MOT_DE_PASSE = 'AtlasSante2026!' // comptes des données fictives (backend/scripts/donnees_fictives.py)

export async function connecter(page, email) {
  await page.goto('/connexion')
  await page.locator('input[name=email]').fill(email)
  await page.locator('input[name=mot_de_passe]').fill(MOT_DE_PASSE)
  await page.getByRole('button', { name: 'Se connecter' }).click()
  await expect(page).not.toHaveURL(/\/connexion/)
}

/** La page ne défile pas horizontalement (les grilles d'agenda défilent dans leur propre cadre). */
export async function verifierSansDebordement(page) {
  const [largeurPage, largeurFenetre] = await page.evaluate(() => [
    document.documentElement.scrollWidth,
    window.innerWidth,
  ])
  expect(largeurPage, `la page déborde de ${largeurPage - largeurFenetre} px`).toBeLessThanOrEqual(largeurFenetre + 1)
}
