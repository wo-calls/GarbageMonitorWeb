const IMAGE = {
  logo: '/images/logo.svg',
  iconUser: '/images/icon-user.svg',
  iconLock: '/images/icon-lock.svg',
  iconEmail: '/images/icon-email.svg',
  iconPhone: '/images/icon-phone.svg',
  iconBack: '/images/icon-back.svg',
  iconAdd: '/images/icon-add.svg',
  iconEmpty: '/images/icon-empty.svg',
  iconTask: '/images/icon-task.svg',
  iconTaskActive: '/images/icon-task-active.svg',
  iconProfile: '/images/icon-profile.svg',
  iconProfileActive: '/images/icon-profile-active.svg',
}

const CATEGORY_COLOR = {
  recyclable: { bg: 'rgba(7, 193, 96, 0.08)', text: '#07a050' },
  hazardous: { bg: 'rgba(255, 107, 53, 0.08)', text: '#d9531e' },
  kitchen: { bg: 'rgba(255, 159, 0, 0.08)', text: '#cc8500' },
  other: { bg: 'rgba(108, 117, 125, 0.08)', text: '#6c757d' },
  default: { bg: 'rgba(250, 81, 81, 0.08)', text: '#c94043' },
}

const PAGE_SIZE = 50

module.exports = {
  IMAGE,
  CATEGORY_COLOR,
  PAGE_SIZE,
}
