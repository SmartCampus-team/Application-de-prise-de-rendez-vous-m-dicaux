import { api } from './client.js'

export const listerSpecialitesAdmin = (options) => api.get('/admin/specialites', options)
export const ajouterSpecialite = (nom) => api.post('/admin/specialites', { nom })
export const modifierSpecialite = (id, champs) => api.patch(`/admin/specialites/${id}`, champs)
export const supprimerSpecialite = (id) => api.delete(`/admin/specialites/${id}`)
