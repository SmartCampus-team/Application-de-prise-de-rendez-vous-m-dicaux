import { api } from './client.js'

export const listerMedecinsAdmin = (options) => api.get('/admin/medecins', options)
/** Renvoie le médecin créé et son mot de passe provisoire, à communiquer une seule fois (RG02). */
export const ajouterMedecin = (medecin) => api.post('/admin/medecins', medecin)
export const modifierMedecin = (id, champs) => api.patch(`/admin/medecins/${id}`, champs)
