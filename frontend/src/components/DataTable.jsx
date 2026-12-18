import Loader from './Loader';

/** Generic table: columns = [{ key, label, render }] */
export default function DataTable({ columns, rows, loading, empty = 'No records found.', keyField = 'id' }) {
  if (loading) return <Loader />;
  if (!rows?.length) return <p className="text-muted py-4 text-center">{empty}</p>;
  return (
    <div className="table-responsive">
      <table className="mf-table">
        <thead>
          <tr>{columns.map((col) => <th key={col.key}>{col.label}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row[keyField]}>
              {columns.map((col) => (
                <td key={col.key}>{col.render ? col.render(row) : row[col.key] ?? '-'}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
