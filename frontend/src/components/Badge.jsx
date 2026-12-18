import { statusVariant } from '../utils/format';

export default function Badge({ value }) {
  return <span className={`badge bg-${statusVariant(value)}`}>{value || '-'}</span>;
}
