// Pictogrammes des tuiles « Spécialité » du prototype Figma, choisis d'après le slug.
const TRACES = {
  generaliste: 'M6 3v5a4 4 0 0 0 8 0V3M10 12v2a5 5 0 0 0 10 0v-3M20 11a2 2 0 1 0 0-4 2 2 0 0 0 0 4',
  cardiologie: 'M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.5-7 10-7 10zM5 12h3l2-3 3 6 2-3h4',
  pediatrie: 'M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16zM9 11h.01M15 11h.01M9.5 15c1.4 1 3.6 1 5 0M12 4c-1 1-1 2.5 0 3',
  dermatologie: 'M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11zM10 15a2 2 0 0 0 2 2',
  ophtalmologie: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
  dentaire:
    'M8 3C5.5 3 4 4.8 4 7.3c0 3 1.2 5 1.9 8.2.5 2.6 1 5.5 2.6 5.5 1.7 0 1.6-4.5 3.5-4.5s1.8 4.5 3.5 4.5c1.6 0 2.1-2.9 2.6-5.5.7-3.2 1.9-5.2 1.9-8.2C20 4.8 18.5 3 16 3c-1.6 0-2.5.8-4 .8S9.6 3 8 3z',
}
const PAR_DEFAUT = 'M12 5v14M5 12h14'

export default function IconeSpecialite({ slug, taille = 24 }) {
  return (
    <svg viewBox="0 0 24 24" width={taille} height={taille} aria-hidden="true">
      <path
        d={TRACES[slug] ?? PAR_DEFAUT}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}
