# Systems Architecture Proposal

## Backend Stack
FastAPI async server using SQLAlchemy async engine.

## Frontend Stack
React.js with TypeScript and Vite. CSS styling via Tailwind CSS.

## Database Stack
PostgreSQL

## Flow Description
User requests enter through API Router, which invokes service layer components. Services query or write data via repositories and return responses.

## Folder Tree Structure
```
app/
├── core/
├── models/
├── services/
└── controllers/
```
