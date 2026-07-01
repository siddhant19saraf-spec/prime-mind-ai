# Contributing to PrimeMind AI

## Code Style

- **Python**: Follow PEP 8. Use type hints. Prefer async/await patterns.
- **TypeScript/React**: Follow the existing component pattern (Radix UI + Tailwind + clsx/cva).
- **No commented-out code**: Remove before committing.
- **No debug print/console.log**: Use structured logging.

## Commit Messages

Use conventional commits:
- `feat:` — New feature
- `fix:` — Bug fix
- `docs:` — Documentation
- `refactor:` — Code change without feature/fix
- `test:` — Adding/updating tests
- `chore:` — Build, CI, tooling

## PR Process

1. Branch from `main`
2. Make focused changes (one logical change per PR)
3. Update tests if applicable
4. Verify all pages load and API endpoints return correct status codes
5. Open PR with description of changes and testing done

## Development Setup

See [README.md](README.md) for quick start. See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed setup.

## Testing

Before submitting, verify:
- All 14 frontend routes return HTTP 200
- Auth flow works (register → login → access protected routes)
- CRUD operations on at least one entity (goals or tasks)
- No 500 errors on expected inputs

## Environment

- Do not commit `.env`, `.env.local`, or `.env.production`
- Keep `requirements.txt` and `package.json` updated
- Add new env vars to `.env.example` and `app/core/config.py`
