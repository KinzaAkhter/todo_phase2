# Frontend Authentication Application

This is a Next.js application with authentication and task management functionality.

## Features

- User registration and authentication
- Secure JWT token management
- Protected routes and task management
- Responsive design for all devices
- Form validation and error handling

## Tech Stack

- Next.js 16+ with App Router
- React 19+
- TypeScript
- Tailwind CSS for styling
- Better Auth for authentication
- JWT for token management

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

1. Install dependencies:

```bash
npm install
```

2. Create a `.env.local` file in the root of the `frontend` directory:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_JWT_SECRET=your-jwt-secret-here
NEXTAUTH_URL=http://localhost:3000
```

3. Run the development server:

```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) with your browser to see the application.

## Project Structure

```
frontend/
├── src/
│   ├── app/                 # Next.js App Router pages
│   │   ├── layout.tsx       # Root layout with auth context
│   │   ├── page.tsx         # Home page
│   │   ├── auth/
│   │   │   ├── sign-up/     # Sign up page
│   │   │   │   └── page.tsx
│   │   │   ├── sign-in/     # Sign in page
│   │   │   │   └── page.tsx
│   │   │   └── sign-out/    # Sign out page
│   │   │       └── page.tsx
│   │   ├── dashboard/       # Protected dashboard page
│   │   │   └── page.tsx
│   │   └── tasks/           # Protected tasks pages
│   │       ├── page.tsx     # Tasks list page
│   │       └── [id]/        # Individual task page
│   │           └── page.tsx
│   ├── components/          # Reusable UI components
│   │   ├── auth/            # Authentication components
│   │   ├── tasks/           # Task management components
│   │   └── ui/              # General UI components
│   ├── lib/                 # Utility functions and services
│   │   ├── auth.ts          # Authentication service functions
│   │   ├── api.ts           # API client with JWT handling
│   │   ├── types.ts         # TypeScript type definitions
│   │   └── validation.ts    # Form validation utilities
│   ├── context/             # React Context providers
│   │   └── AuthContext.tsx  # Authentication context
│   └── hooks/               # Custom React hooks
│       └── useAuth.ts       # Authentication state management
├── public/                  # Static assets
├── styles/                  # Global styles
│   └── globals.css
├── next.config.js           # Next.js configuration
├── package.json             # Dependencies
└── tsconfig.json            # TypeScript configuration
```

## Environment Variables

- `NEXT_PUBLIC_API_BASE_URL`: The URL of your backend API
- `NEXT_PUBLIC_JWT_SECRET`: Secret for JWT token verification (if needed on frontend)
- `NEXTAUTH_URL`: URL for Better Auth

## Scripts

- `npm run dev`: Starts the development server
- `npm run build`: Builds the application for production
- `npm run start`: Starts the production server
- `npm run lint`: Runs ESLint to check for code issues
- `npm run format`: Formats code with Prettier

## Authentication Flow

1. Users can sign up or sign in via the authentication pages
2. Successful authentication stores JWT token in localStorage
3. Token is attached to all protected API requests
4. Protected routes check for valid authentication
5. Users can securely sign out

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License.