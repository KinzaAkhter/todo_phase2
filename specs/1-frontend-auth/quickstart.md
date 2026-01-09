# Quickstart Guide: Frontend Application & Authentication Flow

## Prerequisites

- Node.js 18+ installed
- npm or yarn package manager
- Git for version control
- A backend API with authentication endpoints (or development server)

## Setup Instructions

### 1. Clone and Initialize the Project

```bash
# Clone the repository
git clone <repository-url>
cd <project-directory>

# Install dependencies
npm install
# or
yarn install
```

### 2. Environment Configuration

Create a `.env.local` file in the project root with the following variables:

```env
# Backend API URL
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000

# Authentication Configuration
NEXT_PUBLIC_JWT_SECRET=your-jwt-secret-here
NEXTAUTH_URL=http://localhost:3000
```

### 3. Run the Development Server

```bash
# Start the development server
npm run dev
# or
yarn dev

# The application will be available at http://localhost:3000
```

## Project Structure Overview

```
frontend/
├── src/
│   ├── app/                 # Next.js App Router pages
│   │   ├── layout.tsx       # Root layout with auth context
│   │   ├── page.tsx         # Home page
│   │   ├── auth/
│   │   │   ├── sign-up/
│   │   │   │   └── page.tsx
│   │   │   ├── sign-in/
│   │   │   │   └── page.tsx
│   │   │   └── sign-out/
│   │   │       └── page.tsx
│   │   ├── dashboard/
│   │   │   └── page.tsx
│   │   └── tasks/
│   │       ├── page.tsx
│   │       └── [id]/page.tsx
│   ├── components/          # Reusable UI components
│   │   ├── auth/
│   │   ├── tasks/
│   │   └── ui/
│   ├── lib/                 # Utility functions and services
│   │   ├── auth.ts
│   │   ├── api.ts
│   │   └── types.ts
│   └── hooks/               # Custom React hooks
│       └── useAuth.ts
├── public/
├── styles/
├── next.config.js
├── package.json
└── tsconfig.json
```

## Key Features Setup

### Authentication Flow

1. **Sign Up**: Users can register with email and password
2. **Sign In**: Existing users can log in with their credentials
3. **Protected Routes**: Authenticated users can access task management
4. **Sign Out**: Users can securely end their session

### API Integration

The application includes an API client that:
- Automatically attaches JWT tokens to requests
- Handles authentication errors
- Provides methods for all CRUD operations on tasks

## Development Commands

```bash
# Run development server
npm run dev

# Build for production
npm run build

# Run tests
npm run test

# Lint code
npm run lint

# Format code
npm run format
```

## Authentication Implementation

### Client-Side Authentication

The authentication system is implemented using:
- React Context for global auth state
- Custom hooks for authentication logic
- Higher-order components for route protection
- Secure token storage and management

### API Request Handling

All API requests are handled through a centralized client that:
- Attaches JWT tokens to the Authorization header
- Handles token expiration and refresh
- Provides consistent error handling
- Implements proper loading states

## Running Tests

```bash
# Run all tests
npm run test

# Run tests in watch mode
npm run test:watch

# Run tests with coverage
npm run test:coverage
```

## Troubleshooting

### Common Issues

1. **Authentication not working**: Ensure your backend API is running and accessible
2. **API requests failing**: Check that the `NEXT_PUBLIC_API_BASE_URL` is correctly set
3. **Protected routes not working**: Verify that the authentication context is properly initialized

### Environment Variables

Make sure all required environment variables are set in your `.env.local` file before running the application.

## Next Steps

1. Implement the authentication API endpoints on your backend
2. Connect to your database for user and task management
3. Add additional UI components as needed
4. Implement comprehensive error handling and user feedback
5. Add testing for all components and flows