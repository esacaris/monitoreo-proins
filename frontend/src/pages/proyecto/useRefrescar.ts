import { useQueryClient } from '@tanstack/react-query'

/** Vuelve a cargar los datos del proyecto y los indicadores que dependen de `claves`. */
export default function useRefrescar(proyectoId: number) {
  const queryClient = useQueryClient()
  return async (...claves: string[]) => {
    await Promise.all([
      ...claves.map((c) => queryClient.invalidateQueries({ queryKey: [c, proyectoId] })),
      queryClient.invalidateQueries({ queryKey: ['resumen', proyectoId] }),
      queryClient.invalidateQueries({ queryKey: ['estadisticas'] }),
    ])
  }
}
