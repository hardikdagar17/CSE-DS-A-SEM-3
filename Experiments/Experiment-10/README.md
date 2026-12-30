# VoteSmart

An independent Indian digital-governance-inspired frontend demonstration. VoteSmart has no affiliation with the Government of India or the Election Commission of India.

## Run locally

```sh
npm install
npm run dev
```

Open the local URL printed by Vite. On Windows PowerShell, use `npm.cmd` if script execution blocks `npm`.

```sh
npm run lint
npm run test:smoke
npm run build
npm run preview
```

## Pages and features

- Home, About, How It Works and Contact
- Demo login, registration, citizen dashboard and profile
- Election directory with search and status filters, details and neutral candidate profiles
- Simulated ballot selection, review, confirmation and receipt
- Verification progress, local receipt lookup and transparent election tracking
- Results with Recharts bar and pie charts
- Administration overview, election and candidate management, and searchable voter directory
- Predefined neutral assistant, English/Hindi navigation and selected labels, adjustable text size and responsive navigation

## Implementation

React, Vite, Tailwind CSS, React Router DOM, Lucide React, Framer Motion and Recharts provide the frontend. Shared layout, cards, dialogs, page components, mock data and application state live under `src/`. Administration and analytics load on demand.

All identities, elections, votes and receipts are demonstrations stored in browser storage. Login accepts any demo password of at least six characters and does not authenticate anyone. Passwords and candidate selections are never stored. The one-submission restriction uses the local profile identifier and can be bypassed by editing browser storage. Results use illustrative allocations. Receipt lookup only checks local storage and cannot prove ballot inclusion.

The admin interface is openly accessible for demonstration purposes. There is no backend, database, real OTP, identity verification, secure voting, external AI service or production authorization. Hindi translation covers navigation and selected common labels; detailed content remains in English. Password recovery and contact support are informational demonstrations.

## Verification

The smoke test renders the main citizen and administration page components with sample route parameters. It does not exercise browser interactions or validate visual breakpoints. Use a browser for the full interactive and responsive checks before deployment.
