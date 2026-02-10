# Setup New Page Sub-Skill

## Overview

This sub-skill guides the human to create the `/agentic-framework/instructions/new-page.md` file through structured dialogue and codebase analysis.

**Goal:** Create new-page.md documenting how to wire a new page/screen into the application with verification gates for routing, navigation, data loading, and error handling.

**Scope:** This file documents PAGE/SCREEN WIRING (routing, navigation, data flow, error handling).

---

## The Process

### Non-Negotiable Rules

<CRITICAL_REQUIREMENT type="MANDATORY">

- You MUST scan the codebase for UI framework and routing patterns before asking questions
- You MUST detect framework type (React, Vue, Angular, SwiftUI, Jetpack Compose, etc.)
- You MUST identify routing mechanism (React Router, Vue Router, Angular Router, UINavigationController, Navigation Component, etc.)
- You MUST identify navigation patterns (nav components, tab bars, drawers, etc.)
- You MUST identify data loading patterns (loaders, hooks, ViewModels, repositories)
- You MUST draft sections based on evidence from code
- You MUST present each drafted section for validation before proceeding
- You MUST write validated content to `/agentic-framework/instructions/new-page.md` incrementally
- You MUST perform alignment check before marking complete
- You MUST follow the `/agentic-framework/rules/writing.md` rules
- You MUST use UK English spelling throughout
- You MUST focus on WIRING PATTERNS and RULES, not implementation details
- You MUST reference deliver.md and rules/tdd.md for TDD workflow (NOT enforce TDD in page wiring gates)
- You MUST limit scope to page WIRING verification (route, component, navigation, data, error handling, files)

</CRITICAL_REQUIREMENT>

---

### ENTRY GATE 

```
IF not sub-skill triggered from `setup.md`
  → STOP: This is a sub-skill and MUST NOT run independently
  → TELL: Human to run "Setup Stage 7 - `/agentic-framework/setup.md`"
  → Do not proceed 

IF not read ALL of `/agentic-framework/rules/writing.md`
  → INVALID: Read ALL of `/agentic-framework/rules/writing.md` before proceeding

IF not read ALL of `/agentic-framework/instructions/architecture.md` # Services architectural structure and design principles
  → INVALID: Read ALL of architecture.md before proceeding

LS check if `/agentic-framework/instructions/new-page.md` exists
IF `new-page.md` exists
  → EMPTY `new-page.md` to create a fresh new-page document before proceeding
```


## Phase 1: UI Framework Detection

**Do not skip to questions.** Detect UI framework and patterns first.

### 1.1 Agent Actions (Silent)

```
SEARCH for UI framework indicators:
  - React: *.jsx, *.tsx with JSX syntax, react imports, components/
  - Vue: *.vue files, vue imports, components/
  - Angular: *.component.ts, @angular imports, app/
  - SwiftUI: *.swift with View protocol, @State, NavigationView
  - Kotlin: *.kt with @Composable, Jetpack Compose imports
  - UIKit: *.swift with UIViewController, storyboards/
  - Android Views: *.kt with Activity, Fragment, layouts/
  - Server templates: *.ejs, *.pug, *.erb, *.jinja2, views/

IDENTIFY routing mechanism:
  - React: react-router-dom (Route, Routes), Next.js (app/, pages/), Remix (routes/)
  - Vue: vue-router (createRouter), Nuxt (pages/)
  - Angular: @angular/router (RouterModule, routes)
  - SwiftUI: NavigationStack, NavigationLink
  - UIKit: UINavigationController, segues, storyboards
  - Jetpack Compose: Navigation Component, NavHost, composable()
  - Android Views: Intent navigation, FragmentManager
  - Server: Express routes, Rails routes.rb, Django urls.py

IDENTIFY navigation patterns:
  - Web: Nav components, sidebars, headers, breadcrumbs
  - Mobile: Tab bars, navigation bars, drawers, bottom navigation
  - Location: Dedicated nav components or inline per page

IDENTIFY data loading patterns:
  - React: useEffect, loaders (Remix/React Router), getServerSideProps (Next.js)
  - Vue: onMounted, asyncData (Nuxt), route guards
  - Angular: Resolvers, ngOnInit
  - SwiftUI: onAppear, @StateObject with ViewModel
  - UIKit: viewDidLoad with service calls
  - Jetpack Compose: LaunchedEffect, ViewModel with StateFlow
  - Android Views: onCreate with ViewModel or direct calls

IDENTIFY page structure patterns:
  - File naming: PascalCase, kebab-case, snake_case
  - Directory structure: Flat, nested by feature, nested by type
  - Page templates: Layouts, wrappers, common structure
  - Scaffolding tools: CLI generators, templates

FIND testing patterns for pages:
  - Unit tests: Component/screen rendering tests
  - Integration tests: Navigation flow tests
  - E2E tests: Full user journey tests
  - Test file location: Co-located, separate test directories
```

### 1.2 Present Detection Summary

**Output to human:**

```
UI Framework Detection Summary:

Framework: [React/Vue/Angular/SwiftUI/Jetpack Compose/etc.]
Evidence: [files with framework syntax, imports]

Routing mechanism:
- [System]: [evidence - router files, route definitions]
- Route definition location: [file path or pattern]
- Example routes: [X] routes found

Navigation patterns:
- [Pattern 1]: [location - nav component/tab bar/etc.]
- [Pattern 2]: [location]

Data loading:
- [Pattern]: [hooks/ViewModels/loaders - evidence]
- Example: [file showing pattern]

Page structure:
- Naming: [convention observed]
- Location: [directory pattern]
- Template: [layout/wrapper if present]

Testing:
- [Pattern observed]: [test files for pages]
- Coverage: [X] page tests found

[If NO UI detected:]
No UI framework found. Does this repository have a user interface?

[If UI detected:]
Does this match your UI architecture?

```

**Wait for validation**

**If corrections needed:** Update and re-present

**After validation:** Proceed to "§2. Phase 2: Routing & Route Registration"

---

## 2. Phase 2: Routing & Route Registration

**Draft section documenting how routes are defined and registered.**

### 2.1 Draft "1. Route Registration"

```
1. Route Registration

1.1 Overview

**Routing system**: [React Router/Vue Router/etc.]

**Route definition location**: [file path or directory]

**Route registration pattern**: [centralised/file-based/convention-based]

1.2 Route structure

- Path format: [/path/:id or other convention]
- Parameter extraction: [how params are accessed]
- Nested routes: [how nesting works if applicable]

1.3 Example route definition

[code snippet from codebase]

1.4 Routing Rules

- [Rule 1]: [where to add new route]
- [Rule 2]: [naming convention for paths]
- [Rule 3]: [parameter requirements]
```

### 2.2 Present Draft

**Output to human:**

```
Route Registration (drafted from analysis):

Route Registration

[Draft section with evidence]

Evidence:
- Router config: [file path showing routes]
- [X] existing routes defined
- Pattern: [centralized in routes.tsx / file-based in pages/ / etc.]

Does this capture how routes are registered?

```

**Wait for validation**

**If corrections needed:** Update and re-present

**After validation:** Write to `/agentic-framework/instructions/new-page.md` with:
- Title: `# [Repository Name] New Page`
- Table of Contents section exactly as shown below (use this exact structure)
- Then the Route Registration section

Use this exact Table of Contents structure:
```
# [Repository Name] New Page

## Table of Contents

- [Route Registration](#1-route-registration)
- [Page Component Creation](#2-page-component-creation)
- [Navigation Integration](#3-navigation-integration)
- [Data Loading](#4-data-loading)
- [Verification Gates](#5-verification-gates)
- [File References](#6-file-references)

---
```

Proceed to "§3. Phase 3 - Page Component Creation"


### 2.3 Example (React Router)

```
1. Route Registration

1.1 Overview

**Routing system**: React Router v6

**Route definition location**: `src/routes/index.tsx`

**Route registration pattern**: Centralised route configuration with lazy loading

1.2 Route structure

- Path format: `/resource/:id` for dynamic segments
- Parameter extraction: `useParams()` hook in components
- Nested routes: Child routes nested in parent Route elements

1.3 Example route definition

{
  path: '/users/:userId',
  element: <UserProfile />,
  loader: userProfileLoader,
  children: [
    { path: 'settings', element: <UserSettings /> }
  ]
}

1.4 Routing Rules

- Add new routes to `src/routes/index.tsx` in alphabetical order within section
- Use kebab-case for multi-word paths (`/user-profile`, not `/userProfile`)
- All routes with data dependencies MUST have loader functions
- Dynamic segments use singular nouns (`:userId`, not `:user_id`)
- Protected routes MUST use `ProtectedRoute` wrapper
```

### 2.4 Example (SwiftUI)

```
1. Route Registration

1.1 Overview

**Routing system**: SwiftUI NavigationStack with enum-based routing

**Route definition location**: `App/Navigation/Route.swift`

**Route registration pattern**: Enum cases with associated values for parameters

1.2 Route structure

enum Route: Hashable {
    case home
    case userProfile(userId: String)
    case settings
}

- Navigation: `NavigationLink(value: Route.userProfile(userId: user.id))`
- Parameter extraction: Switch on route enum in navigationDestination

1.3 Example route definition

See Route structure above

1.4 Routing Rules

- Add new route cases to `Route` enum
- Use camelCase for route names
- Include associated values for parameters
- Add navigationDestination case in `ContentView`
- All routes with data dependencies MUST prefetch in onAppear
```

---

## 3. Phase 3 - Page Component Creation

**Document where page components live and how they're structured.**

### 3.1 Draft "2. Page Component"

```
2. Page Component

2.1 Location

[directory path for page components]

2.2 Naming convention

[PascalCase.tsx / kebab-case.vue / etc.]

2.3 Component structure

[functional/class/View protocol/Activity/etc.]

2.4 Required elements

- [Element 1]: [props/parameters/state requirements]
- [Element 2]: [lifecycle hooks/methods]
- [Element 3]: [return/render structure]

2.5 Template/scaffold

[if CLI or template exists]

2.6 File structure

[example file structure for a page]

2.7 Rules

- [Rule 1]: [component structure requirements]
- [Rule 2]: [prop/parameter validation]
- [Rule 3]: [error boundary/error handling requirements]
```

### 3.2 Present Draft

**Output to human:**

```

Page Component Creation (drafted from analysis):

2. Page Component

[Draft section with evidence]

Evidence:
- Existing pages: [directory with X pages]
- Naming: [pattern observed across pages]
- Structure: [common pattern in page files]

Does this capture how page components are created?

```

**Wait for validation**

**If corrections needed:** Update and re-present

**After validation:** Write to `/agentic-framework/instructions/new-page.md`. Proceed to "§4. Phase 4 - Navigation Integration"


### 3.3 Example (React + TypeScript)

```
2. Page Component

2.1 Location

`src/pages/` for top-level pages, `src/features/[feature]/pages/` for feature-specific pages

2.2 Naming convention

PascalCase.tsx (e.g., `UserProfile.tsx`, `ProjectDashboard.tsx`)

2.3 Component structure

Functional components with TypeScript

2.4 Required elements

- Props interface exported (e.g., `export interface UserProfileProps`)
- Error boundary wrapper for all pages that fetch data
- Loading and error states explicitly handled
- Meta tags via Helmet or framework-specific solution

2.5 Template/scaffold

N/A - manually create components

2.6 File structure

UserProfile.tsx           # Main component
UserProfile.test.tsx      # Unit tests
UserProfile.styles.ts     # Styled components (if not using CSS modules)
index.ts                  # Re-export

2.7 Rules

- Export component as named export and default export
- Props interface MUST be exported for testing
- Pages that fetch data MUST handle loading, error, and empty states
- Use ErrorBoundary wrapper: `<PageErrorBoundary><YourPage /></PageErrorBoundary>`
- For TDD workflow (tests first), see  `/agentic-framework/rules/tdd.md`
```

### 3.4 Example (Jetpack Compose)

```
2. Page Component

2.1 Location

`app/src/main/java/com/[company]/[app]/ui/screens/`

2.2 Naming convention

PascalCase with "Screen" suffix (e.g., `UserProfileScreen.kt`, `ProjectDashboardScreen.kt`)

2.3 Component structure

@Composable functions with state hoisting

2.4 Required elements

- ViewModel for state management
- State class for UI state
- Event sealed class for user actions
- Error and loading state handling

2.5 Template/scaffold

N/A - manually create screens

2.6 File structure

UserProfileScreen.kt          # Composable UI
UserProfileViewModel.kt       # State management
UserProfileUiState.kt        # UI state data class
UserProfileEvent.kt          # User event sealed class

2.7 Rules

- All screens MUST have ViewModel (no direct repository calls in composables)
- State MUST be hoisted from ViewModel via StateFlow
- Loading, error, and empty states MUST be handled explicitly
- Navigation MUST be passed as lambda, not called directly
- All user input MUST be validated before sending to ViewModel
- For TDD workflow (tests first), see `/agentic-framework/rules/tdd.md`
```

---

## 4. Phase 4 - Navigation Integration

**Document how pages are added to navigation UI.**

### 4.1 Draft "3. Navigation Integration"

```
3. Navigation Integration

3.1 Navigation component location

[file path]

3.2 Navigation type

[sidebar/header/tab bar/drawer/bottom navigation]

3.3 Adding navigation entry

1. [Step 1 - where to add]
2. [Step 2 - what to add]
3. [Step 3 - validation]

3.4 Navigation structure

[nested/flat/conditional]

3.5 Conditional navigation

[how permissions/auth affect nav]

3.6 Rules

- [Rule 1]: [when page should appear in nav]
- [Rule 2]: [navigation order/grouping]
- [Rule 3]: [active state handling]
```

### 4.2 Present Draft

**Output to human:**

```
Navigation Integration (drafted from analysis):

3. Navigation Integration

[Draft section with evidence]

Evidence:
- Nav component: [file path]
- Navigation items: [X] items found
- Pattern: [how nav items are defined]

Does this capture navigation integration?

```

**Wait for validation**

**If corrections needed:** Update and re-present

**After validation:** Write to `/agentic-framework/instructions/new-page.md`. Proceed to "§5. Phase 5: Data Loading & State Management"


### 4.3 Example (React web app)

```
3. Navigation Integration

3.1 Navigation component location

`src/components/Navigation/NavBar.tsx`

3.2 Navigation type

Sidebar navigation with nested sections

3.3 Adding navigation entry

1. Add route config to `NAV_ITEMS` array in `src/config/navigation.ts`
2. Include icon from `react-icons`, label, path, and required permissions
3. Add E2E test for navigation link in `tests/e2e/navigation.test.ts`

3.4 Navigation structure

Nested by feature area (Admin, Projects, Settings)

3.5 Conditional navigation

Items filtered by `usePermissions()` hook

**Example navigation item**:

{
  label: 'User Profile',
  path: '/users/:userId',
  icon: FiUser,
  permissions: ['users.read'],
  section: 'admin'
}

3.6 Rules

- Only add to navigation if page is user-accessible (not API-only routes)
- Navigation items MUST include permission requirements
- Navigation order within sections MUST be alphabetical
- Active state styling handled automatically via `useLocation()`
- All navigation changes MUST have E2E test for link click
```

### 4.4 Example (iOS app)

```
3. Navigation Integration

3.1 Navigation component location

`App/Navigation/TabBar.swift` for main tabs, `NavigationView` in parent screens for nested nav

3.2 Navigation type

Bottom tab bar for main sections, navigation bar for nested screens

3.3 Adding navigation entry

1. For main sections: Add case to `Tab` enum in `TabBar.swift`
2. Add tab item with icon and label in `TabView`
3. For nested screens: Add `NavigationLink` in parent screen
4. Add UI test for navigation in `[Feature]UITests.swift`

3.4 Navigation structure

Bottom tabs for top-level, hierarchical for nested

3.5 Conditional navigation

Tabs hidden/shown based on `@EnvironmentObject var authState`

**Example tab addition**:

enum Tab {
    case home
    case profile  // New tab
    case settings
}

// In TabView
TabView(selection: $selectedTab) {
    HomeView().tabItem { Label("Home", systemImage: "house") }.tag(Tab.home)
    ProfileView().tabItem { Label("Profile", systemImage: "person") }.tag(Tab.profile)
}

3.6 Rules

- Bottom tabs MUST be 3-5 items maximum (iOS HIG guideline)
- Tab icons MUST use SF Symbols
- Navigation links MUST include accessibility label
- All navigation changes MUST have UI test for tap
- Protected screens MUST check authentication state
```

---

## 5. Phase 5: Data Loading & State Management

**Document how pages load and manage data.**

### 5.1 Draft "4. Data Loading"

```
4. Data Loading

4.1 Data loading pattern

[hooks/loaders/ViewModels/services]

4.2 Location

[where data loading code lives]

4.3 Loading states

[how loading/error/empty states are handled]

4.4 Data flow

1. [Step 1 - where data loading happens]
2. [Step 2 - how data propagates to UI]
3. [Step 3 - how updates are handled]

4.5 State management

[local/global/ViewModel/Redux/etc.]

4.6 Caching

[how data is cached if applicable]

4.7 Rules

- [Rule 1]: [where to fetch data]
- [Rule 2]: [loading state requirements]
- [Rule 3]: [error handling requirements]
- [Rule 4]: [when to use global vs local state]
```

### 5.2 Present Draft

**Output to human:**

```

Data Loading & State Management (drafted from analysis):

## Data Loading

[Draft section with evidence]

Evidence:
- Pattern: [hooks/ViewModels/etc. in X files]
- Loading states: [observed in Y files]
- State management: [library/approach found]

Does this capture data loading approach?

```

**Wait for validation**

**If corrections needed:** Update and re-present

**After validation:** Write to `/agentic-framework/instructions/new-page.md`. Proceed to "§6. Phase 6 - Page Wiring Verification Gates"


### 5.3 Example (React with loaders)

```
4. Data Loading

4.1 Data loading pattern

React Router loaders for initial data, React Query for client-side updates

4.2 Location

Loaders in `src/loaders/[page]-loader.ts`, queries in `src/api/queries/`

4.3 Loading states

Loader shows suspense fallback, React Query provides isLoading/isError states

4.4 Data flow

1. Route loader fetches initial data before render
2. Component accesses data via `useLoaderData()` hook
3. Mutations use React Query mutations with automatic refetch
4. Optimistic updates via React Query's onMutate

4.5 State management

Server state via React Query, UI state local to components, auth state in Context

4.6 Caching

React Query with 5-minute stale time, invalidated on mutations

**Example loader**:

export async function userProfileLoader({ params }: LoaderFunctionArgs) {
  const { userId } = params;
  return queryClient.ensureQueryData({
    queryKey: ['user', userId],
    queryFn: () => fetchUser(userId),
  });
}

4.7 Rules

- All pages with data dependencies MUST use route loaders for initial fetch
- Loaders MUST throw Response objects for errors (not return error states)
- Error boundaries catch loader errors automatically
- Loading states: loader suspense for initial, React Query for updates
- All mutations MUST invalidate relevant queries
- Never fetch in useEffect when loader can be used
- Reference `/agentic-framework/instructions/error-handling.md` for error patterns
```

### 5.4 Example (Android with ViewModel)

```
4. Data Loading

4.1 Data loading pattern

ViewModel with Kotlin Flow, Repository pattern for data access

4.2 Location

ViewModels in `ui/screens/[feature]/`, repositories in `data/repositories/`

4.3 Loading states

Sealed class `UiState<T>` with Loading, Success, Error states

4.4 Data flow

1. ViewModel calls repository on initialization
2. Repository returns Flow<Result<T>>
3. ViewModel maps to UiState and exposes as StateFlow
4. Composable collects StateFlow and renders based on state

4.5 State management

ViewModel holds screen state, Room Database for persistence, DataStore for preferences

4.6 Caching

Room with in-memory cache, background sync via WorkManager

**Example ViewModel**:

class UserProfileViewModel(
    private val userRepository: UserRepository,
    savedStateHandle: SavedStateHandle
) : ViewModel() {
    private val userId: String = checkNotNull(savedStateHandle["userId"])

    val uiState: StateFlow<UiState<User>> = userRepository
        .getUserFlow(userId)
        .map { result -> UiState.fromResult(result) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), UiState.Loading)
}

4.7 Rules

- All screens MUST use ViewModel (never call repository from composable)
- ViewModels MUST expose StateFlow, not mutable state
- All data loading MUST use sealed UiState class
- Error states MUST be explicit (not null/empty treated as error)
- Repository MUST be injected via Hilt
- All database queries MUST use Flow for automatic updates
- Reference `/agentic-framework/instructions/error-handling.md` for error mapping
- Reference `/agentic-framework/instructions/db.md` for Room query patterns
```


---

## 6. Phase 6 - Page Wiring Verification Gates

**Create verification checklist ensuring all page/screen wiring steps are complete.**

### 6.1 Draft "5. Page Wiring Verification"

**MANDATORY:** Use the following example template -

```
5. Page Wiring Verification

**Purpose**: Verify all integration steps for wiring a new [page | screen] into the application.

**Scope**: This checklist verifies page WIRING (routing, navigation, data flow).

Gate 1: Route Registered

IF route not added to routing configuration
  → INVALID: STOP - Add route following Route Registration section before proceeding

IF route added to wrong location
  → INVALID: STOP - Move route to correct file/location per Route Registration section before proceeding

IF route registered correctly
  → VALID: Continue to Gate 2


Gate 2: Page/Screen Component Structure


IF component file not in correct location
  → INVALID: STOP - Move component following "§2. Page Component' section before proceeding

IF component missing required elements (props/parameters, error handling, states, etc.)
  → INVALID: STOP - Add required elements from Page Component section before proceeding

IF component structure matches requirements
  → VALID: Continue to Gate 3


Gate 3: Navigation Integrated


IF page should appear in navigation AND not added to nav config
  → INVALID: STOP - Add navigation entry following "§3. Navigation Integration" before proceeding

IF navigation entry added but missing required fields (icon, label, permissions, etc.)
  → INVALID: STOP - Complete navigation entry per "§3. Navigation Integration" before proceeding

IF navigation correctly configured (or page is not user-accessible)
  → VALID: Continue to Gate 4


Gate 4: Data Loading Configured

IF page requires data AND no data loading mechanism configured
  → INVALID: STOP - Add data loading following "§4. Data Loading" before proceeding

IF data loading exists BUT missing loading/error/empty states
  → INVALID: STOP - Add all required states per "§4. Data Loading" before proceeding

IF page needs no data OR data loading fully configured
  → VALID: Continue to Gate 5

Gate 5: Error Handling Wired

IF page fetches data AND error boundary/error state handling has not been validated
  → INVALID: STOP - VALIDATE against `/agentic-framework/instructions/error-handling.md` # Error handling patterns and conventions for the repository


IF error handling correctly implemented (or page has no error scenarios)
  → VALID: Continue to "§6.2 Present Draft"

```

### 6.2 Present Draft

**Output to human:**

```

Page Wiring Verification Gates (drafted from analysis):

5. Page Wiring Verification

[Draft gates covering route registration, component structure, navigation, data loading, error handling, and file checklist]

These gates verify:
- Route correctly registered in routing system
- Component in correct location with required structure
- Navigation integration (if user-accessible)
- Data loading configured with all states (loading/error/empty)
- Error handling properly wired

Does this cover all page wiring steps?

```

**Wait for validation**

**If corrections needed:** Update and re-present

**After validation:** Write to `/agentic-framework/instructions/new-page.md`. Proceed to "§7. Phase 7: Alignment Check"

---

## 7. Phase 7: Alignment Check

**Review all sections for coherence.**

### 7.1 Check for Issues

READ all drafted sections from agentic-framework/instructions/new-page.md

CHECK:
1. Completeness — All aspects of page/screen wiring covered?
2. Framework accuracy — Instructions match detected framework (web/mobile)?
3. Clarity — Can agent wire pages/screens following this?
4. Conflicts — Any contradictions between sections?
5. Error handling — References to instructions/error-handling.md?
6. Specificity — Are rules specific enough to be actionable?
7. Evidence — All patterns backed by actual code?
8. Gaps — Any page/screen wiring scenarios not addressed?
9. Scope boundary — Does it only focus on wiring content?


### 7.2 Present Findings

**Output to human:**

```

Alignment Check Results:

Completeness: [all wiring aspects covered / gaps found]
Framework accuracy: [matches codebase (web/mobile) / corrections needed]
Clarity: [clear wiring instructions / areas needing detail]
Conflicts: [none / issues found]
Cross-references: [deliver.md, TDD, testing properly linked / missing links]
Error handling: [properly referenced / missing links]
Specificity: [actionable rules / too vague]
Evidence: [backed by code / unsupported patterns]
Gaps: [all wiring scenarios covered / missing scenarios]
Scope boundary: [focuses on wiring only / bleeds into TDD enforcement]

[If issues found:]
Fixes needed:
1. [fix 1]
2. [fix 2]

Shall I apply these fixes?

[If no issues:]
Anything else to add?

```

**If fixes approved:** Apply and re-present

**If no issues:** Proceed to "§Phase 8: Finalise Document"

---

## Phase 8: Finalise Document

**Add file references section and complete.**

### 8.1 Add Final Section

```
6. File References

**Routing:**
- [router configuration file]
- [route definitions location]

**Page components:**
- [directory for pages]
- [example page for reference]

**Navigation:**
- [navigation component file]
- [navigation configuration]

**Data loading:**
- [loaders/ViewModels directory]
- [API/repository directory]

**Example reference**: [Link to canonical page that follows all patterns]

Last edited: [date]

APPEND end marker to file:

---
**END OF DOCUMENT:** Total sections: 6 | Purpose: Page wiring patterns and procedures | Last updated: [DD/MM/YYYY]
```
---

### 8.2 Exit Gate

```
IF  agentic-framework/instructions/new-page.md exists
IF Route registration documented (how to add routes, where, format)
IF Page/screen component creation documented (location, naming, structure, requirements)
IF Navigation integration documented (how to add to nav, when to add)
IF Data loading documented (pattern, loading states, error handling)
IF Page wiring verification gates (6 gates covering all wiring steps)
IF File references complete with links to related documentation
IF Proper cross-references to deliver.md, rules/tdd.md, rules/testing.md, instructions/error-handling.md
IF All patterns backed by evidence from codebase
IF Framework-specific patterns accurately documented (web and/or mobile)
IF Scope correctly limited to page WIRING (not TDD workflow enforcement)

THEN: VALID → Output "§8.3 Phase 8 Complete Output"

STATUS: Sub-skill complete when new-page.md provides clear page/screen wiring instructions with verification gates.
```

### 8.3 Phase 8 Complete Output

**MANDATORY:** After Exit Gate passes, produce this output EXACTLY.

```
---
                    NEW PAGE DOCUMENTATION COMPLETE
---

Documents created:
- agentic-framework/instructions/new-page.md — Page/screen wiring instructions

Sections completed:
✅ Route Registration (how to add routes)
✅ Page/Screen Component (structure and requirements)
✅ Navigation Integration (how to add to nav)
✅ Data Loading (how pages/screens fetch data)
✅ Page Wiring Verification (6 gates to verify complete wiring)
✅ File References (quick lookup)

Summary:
- Framework: [detected framework - web/mobile]
- Routing: [routing system]
- 6 gates enforce correct page/screen wiring
- Cross-references: deliver.md (TDD), rules/testing.md, error-handling.md

---

Start the next setup stage in a new conversation with:
Setup Stage 9 - /agentic-framework/setup.md

---