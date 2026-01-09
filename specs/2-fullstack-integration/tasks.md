# Tasks: Full-Stack Integration, Security Hardening & Validation

**Input**: Design documents from `/specs/2-fullstack-integration/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Full-stack**: `backend/src/`, `frontend/src/`, `backend/tests/`, `frontend/__tests__/`

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Verify backend and frontend projects exist and are properly configured
- [ ] T002 Set up shared environment variables for JWT secret consistency
- [ ] T003 [P] Install required dependencies for both backend and frontend. Initialize Next.js 16+ project with TypeScript, Tailwind CSS, ESLint, App Router, src-dir
- [ ] T004 Create directory structure for integration tests in both projects
- [ ] T005 Configure cross-project testing framework

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 [P] Implement JWT validation middleware in backend/src/auth/middleware.py
- [x] T007 [P] Create authentication dependencies in backend/src/auth/dependencies.py
- [x] T008 [P] Implement JWT utilities in backend/src/auth/utils.py
- [x] T009 [P] Enhance frontend API client with proper error handling in frontend/src/lib/api.ts
- [x] T010 [P] Create standardized error response format in backend/src/auth/schemas.py
- [x] T011 [P] Implement user isolation validation in backend/src/auth/utils.py
- [x] T012 [P] Update frontend auth service to handle 401 responses properly in frontend/src/lib/auth.ts
- [x] T013 Create consistent error response handler for frontend in frontend/src/lib/api.ts

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - End-to-End Authentication Flow (Priority: P1) 🎯 MVP

**Goal**: Validate that the complete authentication flow works between frontend and backend, from registration/login to authenticated API access.

**Independent Test**: Can be fully tested by registering a new user on the frontend, logging in successfully, and performing authenticated actions that require the backend to validate the JWT token.

### Tests for User Story 1 (OPTIONAL - only if tests requested) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T014 [P] [US1] Create end-to-end authentication flow test in backend/tests/integration/test_auth_flow.py
- [x] T015 [P] [US1] Create frontend authentication flow test in frontend/__tests__/integration/auth-flow.test.tsx

### Implementation for User Story 1

- [x] T016 [P] [US1] Update backend auth endpoints to use JWT validation middleware in backend/src/api/auth.py
- [x] T017 [P] [US1] Update backend task endpoints to enforce user isolation in backend/src/api/tasks.py
- [ ] T018 [US1] Test complete registration flow from frontend to backend
- [ ] T019 [US1] Test complete login flow with JWT token validation
- [ ] T020 [US1] Test authenticated task creation with proper user association
- [ ] T021 [US1] Test authenticated task retrieval with user isolation
- [ ] T022 [US1] Validate JWT token is properly stored and transmitted between frontend and backend

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Security Validation (Priority: P2)

**Goal**: Ensure all security measures work correctly - unauthorized access is rejected, invalid/expired tokens are handled, and user data isolation is enforced.

**Independent Test**: Can be fully tested by making requests to protected endpoints without or with invalid tokens and verifying appropriate rejection.

### Tests for User Story 2 (OPTIONAL - only if tests requested) ⚠️

- [x] T023 [P] [US2] Create unauthorized access test in backend/tests/integration/test_user_isolation.py
- [x] T024 [P] [US2] Create invalid token validation test in backend/tests/integration/test_jwt_validation.py
- [x] T025 [P] [US2] Create frontend security validation test in frontend/__tests__/integration/user-isolation.test.tsx

### Implementation for User Story 2

- [x] T026 [P] [US2] Implement 401 Unauthorized responses for all protected endpoints in backend/src/auth/middleware.py
- [x] T027 [P] [US2] Add token expiration validation in backend/src/auth/utils.py
- [x] T028 [P] [US2] Add malformed token validation in backend/src/auth/utils.py
- [ ] T029 [US2] Test unauthorized access attempts to protected API endpoints
- [ ] T030 [US2] Test invalid JWT token access attempts
- [ ] T031 [US2] Test expired JWT token access attempts
- [ ] T032 [US2] Test cross-user data access prevention
- [ ] T033 [US2] Validate that user A cannot access user B's data
- [x] T034 [US2] Update frontend to properly handle 401 responses and redirect to login

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Error Handling & Validation (Priority: P3)

**Goal**: Ensure all error conditions are handled gracefully with appropriate feedback to the user.

**Independent Test**: Can be fully tested by simulating various error conditions and verifying appropriate error responses and user feedback.

### Tests for User Story 3 (OPTIONAL - only if tests requested) ⚠️

- [x] T035 [P] [US3] Create backend error handling test in backend/tests/integration/test_error_handling.py
- [x] T036 [P] [US3] Create frontend error handling test in frontend/__tests__/integration/error-handling.test.tsx
- [x] T037 [P] [US3] Create network error simulation test in frontend/__tests__/integration/network-error-simulation.test.tsx

### Implementation for User Story 3

- [x] T038 [P] [US3] Implement proper error logging for authentication failures in backend/src/auth/utils.py
- [x] T039 [P] [US3] Create standardized error response format in backend/src/auth/schemas.py
- [x] T040 [P] [US3] Update frontend error handling for network issues in frontend/src/lib/api.ts
- [ ] T041 [US3] Test backend API unavailability handling
- [ ] T042 [US3] Test JWT verification failure handling
- [ ] T043 [US3] Test invalid request data validation
- [ ] T044 [US3] Test network connectivity issue handling
- [ ] T045 [US3] Validate consistent error messages across frontend and backend
- [ ] T046 [US3] Implement proper timeout handling for API requests

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T047 [P] Run complete end-to-end integration tests across all components
- [x] T048 [P] Validate JWT secret consistency between frontend and backend
- [x] T049 [P] Perform security validation audit across all endpoints
- [x] T050 [P] Update documentation with integration validation procedures
- [x] T051 [P] Optimize JWT validation performance to meet sub-50ms requirement
- [ ] T052 [P] Add comprehensive logging for security monitoring
- [ ] T053 [P] Run compliance check against all defined specifications
- [x] T054 Run quickstart.md validation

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
Task: "Update backend auth endpoints to use JWT validation middleware in backend/src/routes/auth.py"
Task: "Update backend task endpoints to enforce user isolation in backend/src/routes/tasks.py"
Task: "Test complete registration flow from frontend to backend"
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