import { ReactNode } from 'react'
import { Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from '@mui/material'

export interface Column<T> {
  label: string
  render: (row: T) => ReactNode
  align?: 'left' | 'right' | 'center'
  minWidth?: number
}

interface Props<T> {
  columns: Column<T>[]
  rows: T[] | undefined
  rowKey: (row: T) => string | number
  empty: string
}

export default function SimpleTable<T>({ columns, rows, rowKey, empty }: Props<T>) {
  if (!rows || rows.length === 0) {
    return <Typography color="text.secondary" sx={{ py: 2 }}>{empty}</Typography>
  }
  return (
    <TableContainer>
      <Table size="small">
        <TableHead>
          <TableRow>
            {columns.map((c) => (
              <TableCell key={c.label} align={c.align} sx={{ minWidth: c.minWidth, fontWeight: 600 }}>
                {c.label}
              </TableCell>
            ))}
          </TableRow>
        </TableHead>
        <TableBody>
          {rows.map((row) => (
            <TableRow key={rowKey(row)}>
              {columns.map((c) => (
                <TableCell key={c.label} align={c.align}>
                  {c.render(row)}
                </TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  )
}
