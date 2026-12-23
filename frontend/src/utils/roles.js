export const ROLE_HOME = {
  admin: '/dashboard',
  superadmin: '/dashboard',
  patient: '/patient',
  staff: '/staff',
  doctor: '/doctor',
};

export const homeFor = (role) => ROLE_HOME[role] || '/dashboard';
