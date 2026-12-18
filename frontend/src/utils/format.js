export const formatDate = (value) => {
  if (!value) return '-';
  const date = new Date(value.length === 10 ? `${value}T00:00:00` : value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleDateString('en-IN');
};

export const initial = (name = '') =>
  name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join('');

export const statusVariant = (status) =>
  ({
    confirmed: 'success',
    completed: 'primary',
    pending: 'warning',
    cancelled: 'danger',
    available: 'success',
    busy: 'warning',
    unavailable: 'secondary',
    ready: 'success',
    processing: 'info',
    failed: 'danger',
    uploaded: 'secondary',
  })[status] || 'secondary';
