import 'dart:math';

import 'package:material_ui/material_ui.dart';

import '../theme/app_colors.dart';

/// Shows the live demo in a phone-sized panel on wide browser windows: Khojlo's screens are
/// designed for a phone and would otherwise stretch across a laptop.
class DemoFrame extends StatelessWidget {
  const DemoFrame({super.key, required this.child});

  final Widget child;

  static const wide = 700.0;
  static const panel = Size(440, 940);
  static const _margin = 24.0;

  @override
  Widget build(BuildContext context) {
    final media = MediaQuery.of(context);
    final framed = media.size.width >= wide;
    final size = framed
        ? Size(panel.width, min(panel.height, media.size.height - 2 * _margin))
        : media.size;
    // The same widgets at every width, so resizing the window never restarts the app.
    return DecoratedBox(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [AppColors.plum, AppColors.ink],
        ),
      ),
      child: Center(
        child: SizedBox.fromSize(
          size: size,
          child: ClipRRect(
            borderRadius: BorderRadius.circular(framed ? 32 : 0),
            child: MediaQuery(data: media.copyWith(size: size), child: child),
          ),
        ),
      ),
    );
  }
}
