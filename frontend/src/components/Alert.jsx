import { useEffect, useRef } from 'react';

const TYPE_MAP = {
  success: 'success',
  error: 'danger',
  danger: 'danger',
  warning: 'warning',
  info: 'info',
};

export default function Alert({ message, type, variant, onClose, autoDismiss = 5000 }) {
  const resolved = TYPE_MAP[variant || type] || 'danger';
  const onCloseRef = useRef(onClose);
  onCloseRef.current = onClose;

  useEffect(() => {
    if (!message || !onClose || !autoDismiss) return undefined;
    const timer = setTimeout(() => onCloseRef.current?.(), autoDismiss);
    return () => clearTimeout(timer);
  }, [message, Boolean(onClose), autoDismiss]);

  if (!message) return null;
  return (
    <div className={`alert alert-${resolved} d-flex justify-content-between align-items-center`} role="alert">
      <span>{message}</span>
      {onClose && <button type="button" className="btn-close" onClick={onClose} aria-label="Close" />}
    </div>
  );
}
