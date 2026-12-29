import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:khojlo/core/demo_config.dart';
import 'package:khojlo/core/models/user.dart';
import 'package:khojlo/core/realtime/realtime_service.dart';
import 'package:khojlo/core/theme/app_theme.dart';
import 'package:khojlo/core/ui/demo_frame.dart';
import 'package:khojlo/features/auth/auth_controller.dart';
import 'package:khojlo/features/auth/data/auth_repository.dart';
import 'package:khojlo/features/auth/presentation/auth_screen.dart';
import 'package:material_ui/material_ui.dart';

/// Remembers who signed in.
class _Repo implements AuthRepository {
  final signIns = <(String, String)>[];

  @override
  Future<AppUser> login({required String email, required String password}) async {
    signIns.add((email, password));
    return AppUser(
      id: 1,
      email: email,
      fullName: 'Demo',
      role: UserRole.customer,
      avatarTone: 'gold',
      initials: 'D',
      interests: const ['cafes'],
      isVerified: true,
      hasPassword: true,
      needsPrivacyConsent: false,
    );
  }

  @override
  dynamic noSuchMethod(Invocation invocation) => throw UnimplementedError();
}

Future<_Repo> _pump(WidgetTester tester, {required bool demo}) async {
  tester.view.physicalSize = const Size(500, 1600);
  tester.view.devicePixelRatio = 1;
  addTearDown(tester.view.reset);
  final repo = _Repo();
  final router = GoRouter(initialLocation: '/auth', routes: [
    GoRoute(path: '/auth', builder: (_, _) => AuthScreen(demo: demo)),
    GoRoute(path: '/home', builder: (_, _) => const Scaffold(body: Text('HOME'))),
  ]);
  await tester.pumpWidget(ProviderScope(
    overrides: [authControllerProvider.overrideWith((ref) => AuthController(repo))],
    child: MaterialApp.router(theme: AppTheme.light(), routerConfig: router),
  ));
  await tester.pump();
  return repo;
}

void main() {
  testWidgets('the live demo opens a shared account in one tap', (tester) async {
    final repo = await _pump(tester, demo: true);
    expect(find.text('Continue with Google'), findsNothing);
    await tester.tap(find.text('Explore as an owner'));
    await tester.pumpAndSettle();
    expect(repo.signIns, [(DemoConfig.owner, DemoConfig.password)]);
    expect(find.text('HOME'), findsOneWidget);
  });

  testWidgets('a normal build does not mention the demo accounts', (tester) async {
    await _pump(tester, demo: false);
    expect(find.text('Explore as a customer'), findsNothing);
    expect(find.text('Continue with Google'), findsOneWidget);
  });

  testWidgets('a wide window shows the demo at phone width', (tester) async {
    late Size seen;
    final app = MaterialApp(
        home: DemoFrame(child: Builder(builder: (context) {
      seen = MediaQuery.sizeOf(context);
      return const SizedBox.expand();
    })));
    addTearDown(tester.view.reset);
    tester.view.devicePixelRatio = 1;
    tester.view.physicalSize = const Size(1280, 800);
    await tester.pumpWidget(app);
    expect(seen, const Size(440, 752));
    tester.view.physicalSize = const Size(400, 800);
    await tester.pumpAndSettle();
    expect(seen, const Size(400, 800));
  });

  test('without live events the app stays offline, so an open chat polls', () {
    final realtime = OfflineRealtime()..start();
    expect(realtime.status, RealtimeStatus.offline);
  });
}
