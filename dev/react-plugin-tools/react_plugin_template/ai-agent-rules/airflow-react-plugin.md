<!--
 Licensed to the Apache Software Foundation (ASF) under one
 or more contributor license agreements.  See the NOTICE file
 distributed with this work for additional information
 regarding copyright ownership.  The ASF licenses this file
 to you under the Apache License, Version 2.0 (the
 "License"); you may not use this file except in compliance
 with the License.  You may obtain a copy of the License at

   http://www.apache.org/licenses/LICENSE-2.0

 Unless required by applicable law or agreed to in writing,
 software distributed under the License is distributed on an
 "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
 KIND, either express or implied.  See the License for the
 specific language governing permissions and limitations
 under the License.
 -->

# Airflow React Plugin Guidelines

- Keep components as typed functional React components. Do not introduce class components.
- Prefer the Chakra UI components and theme tokens already used by this template instead of adding a parallel
  styling system.
- Avoid `useEffect` for derived state. Compute derived values during render, or store only user-controlled
  overrides in state.
- Keep plugin code self-contained. Do not deep-import from Airflow core UI internals that are not part of this
  template's package dependencies.
- Preserve the shared React setup in `vite.config.ts`; bundling a second React instance can break plugins
  loaded by the Airflow UI.
- Use accessible controls: label icon-only buttons, support keyboard interaction, and avoid click-only behavior
  for interactive elements.
- Add focused tests for new behavior with Vitest and Testing Library. Prefer assertions that a user-observable
  behavior changed over snapshots.
- Before proposing changes, run `pnpm lint`, `pnpm test`, and `pnpm build` in the generated plugin when the
  touched surface can affect those checks.
