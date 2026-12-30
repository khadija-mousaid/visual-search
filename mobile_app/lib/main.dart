import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';

import 'recherche_page.dart';

// Spring Boot only, never FastAPI. On an Android emulator, use
// --dart-define=API_URL=http://10.0.2.2:8080
const apiUrl = String.fromEnvironment('API_URL',
    defaultValue: 'http://localhost:8080');

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Recherche visuelle',
        debugShowCheckedModeBanner: false,
        theme: ThemeData(colorSchemeSeed: const Color(0xFF0F6E66)),
        home: const HomePage(),
      );
}

class SearchPage extends StatefulWidget {
  const SearchPage({super.key});

  @override
  State<SearchPage> createState() => _SearchPageState();
}

class _SearchPageState extends State<SearchPage> {
  XFile? _file;
  Uint8List? _preview;
  String _category = '';
  List<String> _categories = [];
  List<dynamic> _results = [];
  bool _loading = false;
  String? _error;
  int _requestId = 0;

  @override
  void initState() {
    super.initState();
    _loadCategories();
  }

  Future<void> _loadCategories() async {
    try {
      final response = await http.get(Uri.parse('$apiUrl/api/categories'));
      if (response.statusCode != 200) throw Exception();
      final names = List<String>.from(jsonDecode(response.body));
      if (mounted) setState(() => _categories = names);
    } catch (_) {
      if (mounted) setState(() => _error = 'Catégories indisponibles');
    }
  }

  Future<void> _pickImage() async {
    final file = await ImagePicker().pickImage(source: ImageSource.gallery);
    if (file == null) return;
    final bytes = await file.readAsBytes();
    if (!mounted) return;
    setState(() {
      _file = file;
      _preview = bytes;
    });
    await _search();
  }

  Future<void> _search() async {
    if (_file == null) return;
    final requestId = ++_requestId; // Ignore answers of older searches
    setState(() {
      _loading = true;
      _error = null;
      _results = [];
    });

    var results = <dynamic>[];
    String? error;
    try {
      final uri = Uri.parse('$apiUrl/api/visual-search')
          .replace(queryParameters: {'category': _category});
      final request = http.MultipartRequest('POST', uri)
        ..files.add(http.MultipartFile.fromBytes('file', _preview!,
            filename: _file!.name));
      final response = await http.Response.fromStream(await request.send());
      if (response.statusCode == 200) {
        results = jsonDecode(utf8.decode(response.bodyBytes));
      } else {
        error = 'Erreur ${response.statusCode}';
      }
    } catch (_) {
      error = 'Le serveur ne répond pas';
    }

    if (!mounted || requestId != _requestId) return;
    setState(() {
      _results = results;
      _error = error;
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Recherche visuelle')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (_preview != null)
            Image.memory(_preview!, height: 220)
          else
            const Padding(
              padding: EdgeInsets.all(32),
              child: Text('Choisissez une photo pour trouver des produits proches.',
                  textAlign: TextAlign.center),
            ),
          const SizedBox(height: 12),
          FilledButton.icon(
            onPressed: _pickImage,
            icon: const Icon(Icons.image_search),
            label: const Text('Choisir une image'),
          ),
          DropdownButton<String>(
            isExpanded: true,
            value: _category,
            items: [
              const DropdownMenuItem(
                  value: '', child: Text('Toutes les catégories')),
              for (final name in _categories)
                DropdownMenuItem(
                    value: name, child: Text(name.replaceAll('_', ' '))),
            ],
            onChanged: (value) {
              setState(() => _category = value ?? '');
              _search();
            },
          ),
          if (_loading) const Center(child: CircularProgressIndicator()),
          if (_error != null)
            Text(_error!, style: const TextStyle(color: Colors.red)),
          GridView.builder(
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
                maxCrossAxisExtent: 240,
                mainAxisExtent: 280,
                crossAxisSpacing: 8,
                mainAxisSpacing: 8),
            itemCount: _results.length,
            itemBuilder: (context, index) => _productCard(_results[index]),
          ),
        ],
      ),
    );
  }

  Widget _productCard(dynamic product) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(8),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Expanded(
              child: Center(
                child: Image.network('$apiUrl${product['imageUrl']}',
                    fit: BoxFit.contain),
              ),
            ),
            const SizedBox(height: 8),
            Text(product['title'],
                maxLines: 2, overflow: TextOverflow.ellipsis),
            Text((product['category'] as String).replaceAll('_', ' '),
                maxLines: 1, overflow: TextOverflow.ellipsis),
            Text(
                'Similarité ${(product['similarity'] as num).toStringAsFixed(3)}',
                style: TextStyle(color: Theme.of(context).colorScheme.primary)),
          ],
        ),
      ),
    );
  }
}

class HomePage extends StatefulWidget {
  const HomePage({super.key});

  @override
  State<HomePage> createState() => _HomePageState();
}

class _HomePageState extends State<HomePage> {
  int _tab = 0;

  @override
  Widget build(BuildContext context) => Scaffold(
        body: IndexedStack(
            index: _tab, children: const [SearchPage(), RecherchePage()]),
        bottomNavigationBar: NavigationBar(
          selectedIndex: _tab,
          onDestinationSelected: (index) => setState(() => _tab = index),
          destinations: const [
            NavigationDestination(icon: Icon(Icons.image_search), label: 'Image'),
            NavigationDestination(icon: Icon(Icons.search), label: 'Texte'),
          ],
        ),
      );
}
