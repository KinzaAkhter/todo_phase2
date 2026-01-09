# Tasks: Frontend Application & Authentication Flow

**Input**: Design documents from `/specs/1-frontend-auth/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `frontend/src/`, `frontend/public/`, `frontend/styles/`
- Paths adjusted based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create frontend project structure per implementation plan
- [x] T002 Initialize Next.js 16+ project with TypeScript, React, and required dependencies
- [x] T003 [P] Configure linting and formatting tools (ESLint, Prettier)
- [x] T004 [P] Set up environment configuration management (.env files)
- [x] T005 Create basic Next.js App Router layout structure

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 [P] Create authentication service functions in frontend/src/lib/auth.ts
- [x] T007 [P] Create API client with JWT handling in frontend/src/lib/api.ts
- [x] T008 [P] Define TypeScript type definitions in frontend/src/lib/types.ts
- [x] T009 [P] Set up React Context for authentication state management
- [x] T010 [P] Create custom useAuth hook in frontend/src/hooks/useAuth.ts
- [x] T011 [P] Configure Better Auth integration in frontend/src/lib/auth.ts
- [x] T012 [P] Set up global styles and responsive CSS in frontend/styles/globals.css

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - User Registration and Authentication (Priority: P1) 🎯 MVP

**Goal**: Enable new users to register, sign in, and maintain authenticated sessions

**Independent Test**: Can be fully tested by registering a new user account, logging in successfully, and maintaining an active session that persists across page refreshes.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T013 [P] [US1] Contract test for auth endpoints in frontend/__tests__/contract/test_auth.js
- [ ] T014 [P] [US1] Integration test for user registration flow in frontend/__tests__/integration/test_registration.js

### Implementation for User Story 1

- [x] T015 [P] [US1] Create AuthForm component in frontend/src/components/auth/AuthForm.tsx
- [x] T016 [P] [US1] Create sign-up page in frontend/src/app/auth/sign-up/page.tsx
- [x] T017 [P] [US1] Create sign-in page in frontend/src/app/auth/sign-in/page.tsx
- [x] T018 [US1] Implement authentication API calls in frontend/src/lib/auth.ts
- [x] T019 [US1] Implement JWT token storage and retrieval in frontend/src/lib/auth.ts
- [x] T020 [US1] Add session persistence across page refreshes in frontend/src/hooks/useAuth.ts
- [x] T021 [US1] Create basic layout with auth context in frontend/src/app/layout.tsx

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Protected Task Management (Priority: P2)

**Goal**: Allow authenticated users to create, view, update, and delete tasks with JWT token in API requests

**Independent Test**: Can be fully tested by authenticating a user, making API calls to create/read/update/delete tasks, and verifying that all requests include the JWT token in headers.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [ ] T022 [P] [US2] Contract test for task endpoints in frontend/__tests__/contract/test_tasks.js
- [ ] T023 [P] [US2] Integration test for task CRUD flow in frontend/__tests__/integration/test_task_crud.js

### Implementation for User Story 2

- [x] T024 [P] [US2] Create Task model type in frontend/src/lib/types.ts
- [x] T025 [P] [US2] Create TaskList component in frontend/src/components/tasks/TaskList.tsx
- [x] T026 [P] [US2] Create TaskItem component in frontend/src/components/tasks/TaskItem.tsx
- [x] T027 [P] [US2] Create TaskForm component in frontend/src/components/tasks/TaskForm.tsx
- [x] T028 [US2] Implement task API service in frontend/src/lib/api.ts
- [x] T029 [US2] Create tasks list page in frontend/src/app/tasks/page.tsx
- [x] T030 [US2] Create individual task page in frontend/src/app/tasks/[id]/page.tsx
- [x] T031 [US2] Implement task CRUD operations with JWT headers in frontend/src/lib/api.ts

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Access Control and Session Management (Priority: P3)

**Goal**: Prevent unauthenticated users from accessing protected routes and provide secure logout functionality

**Independent Test**: Can be fully tested by attempting to access protected routes without authentication (should redirect) and by logging out (should clear session and redirect).

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [ ] T032 [P] [US3] Contract test for protected route access in frontend/__tests__/contract/test_protected_routes.js
- [ ] T033 [P] [US3] Integration test for logout functionality in frontend/__tests__/integration/test_logout.js

### Implementation for User Story 3

- [x] T034 [P] [US3] Create ProtectedRoute component in frontend/src/components/auth/ProtectedRoute.tsx
- [x] T035 [P] [US3] Create sign-out page in frontend/src/app/auth/sign-out/page.tsx
- [x] T036 [US3] Implement route protection logic in frontend/src/components/auth/ProtectedRoute.tsx
- [x] T037 [US3] Implement secure logout functionality in frontend/src/lib/auth.ts
- [x] T038 [US3] Redirect unauthenticated users from protected routes in frontend/src/components/auth/ProtectedRoute.tsx
- [x] T039 [US3] Update dashboard page to show user-specific content in frontend/src/app/dashboard/page.tsx

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T040 [P] Add responsive design to all components using Tailwind CSS
- [x] T041 [P] Add error handling and user feedback components
- [x] T042 [P] Add loading states and spinners to UI components
- [x] T043 Add token expiration handling and refresh mechanism
- [x] T044 [P] Add form validation to all input components
- [x] T045 Add proper error boundaries and global error handling
- [x] T046 [P] Documentation updates in README.md
- [x] T047 Run quickstart.md validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Depends on authentication from US1
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on authentication from US1

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All tests for a user story marked [P] can run in parallel
- Models within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch all components for User Story 1 together:
Task: "Create AuthForm component in frontend/src/components/auth/AuthForm.tsx"
Task: "Create sign-up page in frontend/src/app/auth/sign-up/page.tsx"
Task: "Create sign-in page in frontend/src/app/auth/sign-in/page.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2 (depends on auth from US1)
   - Developer C: User Story 3 (depends on auth from US1)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence