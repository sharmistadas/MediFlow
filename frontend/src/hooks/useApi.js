import { useCallback, useState } from 'react';
import { errorMessage } from '../services/api';

/** Small hook that standardises loading / error state around async API calls. */
export function useApi(initial = null) {
  const [data, setData] = useState(initial);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const run = useCallback(async (fn) => {
    setLoading(true);
    setError('');
    try {
      const result = await fn();
      setData(result);
      return result;
    } catch (err) {
      const message = errorMessage(err);
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return { data, setData, loading, error, run };
}
