using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace LT.EditorTools
{
    public static partial class SceneBuilder
    {
        static Transform Node(string n, Transform p, Vector3 pos, float yaw = 0)
        {
            var t = new GameObject(n).transform;
            t.SetParent(p, false);
            t.localPosition = pos;
            t.localRotation = Quaternion.Euler(0, yaw, 0);
            return t;
        }
        static Transform Prop(string model, string name, Transform parent, Vector3 p, float yaw, float scale = 1)
        {
            var r = Node(name, parent, p, yaw);
            var g = Put(model, r, Vector3.zero);
            g.transform.SetParent(r, false);
            g.transform.localPosition = Vector3.zero;
            g.transform.localRotation = Model(model).transform.rotation;
            g.transform.localScale = Model(model).transform.localScale * scale;
            return r;
        }

        [MenuItem("Legal Tenderizer/Build Game Scene")]
        public static void BuildGame()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            BuildEnvironment();
            BuildPost();
            BuildPile();
            BuildLighting();
            var cam = BuildCamera();
            var pr = GameObject.Find("Pile").GetComponent<PileRenderer>();
            var bm = pr.bundleMat;
            var lod0 = pr.lod0;
            // ---- lobby ----
            var lobby = new GameObject("LobbyProps").transform;
            var cols = new GameObject("PropColliders").transform;
            var gus = Prop("Props/Shredder", "Gus", lobby, new Vector3(0, 0, -46.75f), 0);
            var sh = gus.gameObject.AddComponent<Shredder>();
            sh.model = gus.GetChild(0);
            sh.mouth = Node("Mouth", gus, new Vector3(0, 1.46f, .55f));
            sh.chute = Node("Chute", gus, new Vector3(2.75f, .95f, .35f), 40);
            var ml = Node("MouthGlow", sh.mouth, new Vector3(0, .15f, .35f)).gameObject.AddComponent<Light>();
            ml.color = new Color(1, .70f, .42f);
            ml.range = 4;
            ml.intensity = 2.2f;
            Wall(cols, new Vector3(0, 1.4f, -46.7f), new Vector3(4.4f, 2.9f, 2.3f), "GusCol");
            var teller = Prop("Props/Teller", "Teller", lobby, new Vector3(-15.1f, 0, -41.5f), 90);
            Wall(cols, new Vector3(-15.2f, 1.5f, -41.5f), new Vector3(1.1f, 3, 1.8f));
            var finds = Prop("Props/Finds", "Finds", lobby, new Vector3(-9, 0, -47.75f), 0);
            var board = Prop("Props/SkillBoard", "PlanBoard", lobby, new Vector3(9.2f, 0, -47.8f), 0);
            var bay = Prop("Props/DroneBay", "DroneBay", lobby, new Vector3(15.8f, 2.7f, -40.5f), -90);
            var pump = Prop("Props/AutoPump", "Siphon", lobby, new Vector3(-3.6f, 0, -46.9f), 0);
            pump.gameObject.SetActive(false);
            var nickel = Prop("Props/Nickel", "Nickel", lobby, new Vector3(4.4f, 0, -44.6f), 20, 1.12f);
            nickel.gameObject.AddComponent<Raccoon>();
            Wall(cols, new Vector3(4.4f, .7f, -44.6f), new Vector3(.7f, 1.5f, .7f));
            var door = Prop("Props/VaultDoor", "VaultDoor", lobby, new Vector3(0, -20, 8.1f), 180);
            void Spot(Vector3 p, Vector3 at, Color c, float i, float r, float ang, bool sd = false) =>
                Lamp(lobby, p, c, i, r, LightType.Spot, Quaternion.LookRotation(at - p), ang, sd);
            Spot(new Vector3(-2.6f, 5.6f, -41.8f), gus.position + Vector3.up * 1.2f, new Color(1, .86f, .66f), 150, 12, 62, true);
            Spot(new Vector3(3.4f, 5.4f, -41.6f), gus.position + new Vector3(.6f, 1.4f, 0), new Color(.62f, .74f, 1), 80, 12, 62);
            Spot(new Vector3(-9, 5.6f, -43.6f), finds.position + Vector3.up * 2, new Color(1, .86f, .62f), 110, 10, 66);
            Spot(new Vector3(9.2f, 5.6f, -43.4f), board.position + Vector3.up * 2.6f, new Color(1, .9f, .72f), 120, 10, 78);
            Spot(new Vector3(-11.4f, 5.4f, -41.5f), teller.position + Vector3.up * 1.5f, new Color(1, .8f, .45f), 110, 9, 62);
            Spot(new Vector3(0, -16.6f, 2.4f), new Vector3(0, -18, 8), new Color(1, .8f, .5f), 60, 10, 78);
            Dress(lobby, cols);
            // express buttons
            var btn = new GameObject("Express").transform;
            void Btn(string n, Vector3 p, float yaw) { var r = Prop("Props/Express", n, btn, p, yaw); }
            if (Model("Props/Express"))
            {
                Btn("Lobby0", new Vector3(15.75f, 1.45f, -34.6f), -90);
                for (int l = 1; l < 5; l++)
                    Btn("Level" + l, new Vector3(5, VaultLayout.LevelY(l) + 1.45f, -VaultLayout.LevelHalf[l] + .16f), 0);
            }
            // ---- player ----
            var pgo = new GameObject("Player") { layer = 2 };
            pgo.transform.position = new Vector3(0, .1f, -38.5f);
            var cc = pgo.AddComponent<CharacterController>();
            cc.radius = .3f;
            cc.height = 1.7f;
            cc.center = new Vector3(0, .92f, 0);
            cc.stepOffset = .3f;
            cc.slopeLimit = 60;
            cc.skinWidth = .04f;
            var pl = pgo.AddComponent<Player>();
            pl.head = Node("Head", pgo.transform, Vector3.up * 1.62f);
            cam.transform.SetParent(pl.head, false);
            cam.transform.localPosition = Vector3.zero;
            cam.transform.localRotation = Quaternion.identity;
            pl.cam = cam;
            cam.gameObject.AddComponent<AudioListener>();
            pgo.AddComponent<Tools>();
            var vmT = Node("ViewModel", cam.transform, Vector3.zero);
            var vm = vmT.gameObject.AddComponent<ViewModel>();
            vm.armPrefab = Model("Player/Rig_Arm");
            vm.bucketPrefab = Model("Player/Bucket");
            vm.shovelPrefab = Model("Player/Shovel");
            vm.vacuumPrefab = Model("Player/Vacuum");
            vm.bundleMesh = lod0;
            vm.bundleMat = bm;
            // ---- systems ----
            var sys = new GameObject("Systems");
            sys.AddComponent<Game>();
            sys.AddComponent<Director>();
            sys.AddComponent<AutoQuality>();
            sys.AddComponent<Talk>();
            new GameObject("Vfx").AddComponent<Vfx>();
            new GameObject("Sfx").AddComponent<Sfx>();
            var fly = new GameObject("Fly").AddComponent<Fly>();
            fly.mesh = pr.lod1;
            fly.mat = bm;
            var w = new GameObject("World").AddComponent<World>();
            w.relicsPrefab = Model("Props/Relics");
            w.chestPrefab = Model("Props/Chest");
            w.cratePrefab = Model("Props/Crate");
            w.keyPrefab = Model("Props/Key");
            w.hatsPrefab = Model("Props/Hats");
            w.bundleMesh = lod0;
            w.bundleMat = bm;
            w.teller = teller;
            w.finds = finds;
            w.pump = pump;
            w.nickel = nickel;
            w.buttons = btn;
            var fl = new GameObject("Flock").AddComponent<Flock>();
            fl.dronePrefab = Model("Props/Drone");
            fl.bay = bay;
            fl.bundleMat = bm;
            fl.bundleMesh = pr.lod1;
            BuildExtra(sys, lobby);
            Signs(lobby, board, finds, teller, bay);
            sys.AddComponent<Timelapse>();
            Finale(sys, door);
            EditorSceneManager.SaveScene(EditorSceneManager.GetActiveScene(), "Assets/Scenes/Game.unity");
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene("Assets/Scenes/Game.unity", true) };
        }
        static Transform Child(string model, string child, Transform parent, Vector3 p, float yaw, float s = 1)
        {
            var r = Node(child, parent, p, yaw);
            foreach (var t in Model(model).GetComponentsInChildren<Transform>(true))
                if (t.name == child)
                {
                    var g = Object.Instantiate(t.gameObject);
                    g.name = child;
                    g.transform.SetParent(r, false);
                    g.transform.localPosition = Vector3.zero;
                    g.transform.localRotation = t.rotation;
                    g.transform.localScale = t.lossyScale * s;
                    return r;
                }
            Debug.LogError("missing " + child);
            return r;
        }
        static void Dress(Transform lobby, Transform cols)
        {
            const string m = "Props/Dressing";
            if (!Model(m)) return;
            Transform D(string n, float x, float z, float yaw, float y = 0) => Child(m, n, lobby, new Vector3(x, y, z), yaw);
            D("Confetti", 3.1f, -45.9f, 20);
            D("Boxes", 14.1f, -46.9f, 0);
            D("Boombox", 14.1f, -46.9f, -8, .94f);
            D("Table", -13.9f, -46.8f, 4);
            D("Duffel", 6.1f, -45.9f, -24);
            D("Vent", -15.82f, -35.6f, 90);
            D("Palm", -15.1f, -32.9f, 0);
            D("Palm", 15.1f, -32.9f, 120);
            D("Palm", -15.2f, -44.4f, 60);
            foreach (float z in new[] { -43.1f, -39.9f })
            {
                D("Post", -14.6f, z, 0);
                D("Post", -13, z, 0);
                D("Rope", -14.6f, z, 0);
                Wall(cols, new Vector3(-13.8f, .5f, z), new Vector3(1.8f, 1.1f, .2f));
            }
            Wall(cols, new Vector3(14.3f, .5f, -46.9f), new Vector3(1.6f, 1, .8f));
            Wall(cols, new Vector3(-13.9f, .5f, -46.8f), new Vector3(1.8f, 1, .8f));
            Wall(cols, new Vector3(6.1f, .2f, -45.9f), new Vector3(1, .4f, .6f));
        }
        static void Signs(Transform lobby, Transform board, Transform finds, Transform teller, Transform bay)
        {
            const string m = "Props/Signs";
            Child(m, "Sign_Plan", board, new Vector3(0, 4.26f, .20f), 0);
            Child(m, "Sign_Finds", finds, new Vector3(0, 3.42f, .19f), 0);
            Child(m, "Sign_Teller", teller, new Vector3(0, 1.92f, .495f), 0);
            Child(m, "Sign_Magpies", bay, new Vector3(0, .85f, .06f), 0);
            var v = GameObject.Find("Vault").transform;
            Child(m, "Sign_Trust", v, new Vector3(0, 10.4f, VaultLayout.Half - .32f), 180);
            for (int l = 1; l < 5; l++)
            {
                bool last = l == 4;
                float h = VaultLayout.LevelHalf[l] - .30f;
                Child(m, "Sign_L" + l, v,
                      last ? new Vector3(h, VaultLayout.LevelY(l) + 2.4f, 0) : new Vector3(0, VaultLayout.LevelY(l) + 2.3f, h),
                      last ? -90 : 180);
            }
            Child(m, "Sign_L0", v, new Vector3(0, VaultLayout.LevelY(0) + 2f, VaultLayout.Half - .30f), 180);
            var lit =
                Mat("Assets/Art/SignGold.mat", "LT/Prop",
                    x =>
                    {
                        x.CopyPropertiesFromMaterial(AssetDatabase.LoadAssetAtPath<Material>("Assets/Art/Materials/Gold.mat"));
                        x.shader = Shader.Find("LT/Prop");
                        x.SetFloat("_Metallic", .35f);
                        x.SetColor("_Emission", new Color(.62f, .34f, .05f));
                    });
            foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsSortMode.None))
                if (r.name.StartsWith("Sign_"))
                {
                    var ms = r.sharedMaterials;
                    for (int i = 0; i < ms.Length; i++)
                        if (ms[i] && (ms[i].name == "Gold" || ms[i].name == "Brass")) ms[i] = lit;
                    r.sharedMaterials = ms;
                }
            foreach (var r in board.GetComponentsInChildren<Renderer>())
                if (r.name == "Board")
                    r.sharedMaterial =
                        Mat("Assets/Art/Plan.mat", "LT/Plan", x => x.SetVector("_Centre", board.position + Vector3.up * 2.45f));
        }
        static void Finale(GameObject sys, Transform door)
        {
            var e = sys.AddComponent<Ending>();
            e.door = door;
            var white = Mat("Assets/Art/White.mat", "Universal Render Pipeline/Unlit",
                            x => x.SetColor("_BaseColor", new Color(3, 2.9f, 2.6f)));
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Object.DestroyImmediate(q.GetComponent<Collider>());
            q.name = "Beyond";
            q.transform.SetParent(door, false);
            q.transform.localPosition = new Vector3(0, 2, -1.3f);
            q.transform.localRotation = Quaternion.Euler(0, 180, 0);
            q.transform.localScale = new Vector3(5, 5, 1);
            q.GetComponent<Renderer>().sharedMaterial = white;
            Transform Stage(string n, Vector3 p, params string[] parts)
            {
                var s = new GameObject(n).transform;
                s.position = p;
                foreach (var c in parts) Child("Props/EndSet", c, s, Vector3.zero, 0);
                return s;
            }
            void Who(Transform s, string n, string model, Vector3 p, float yaw)
            {
                var r = Prop(model, n, s, p, yaw).gameObject.AddComponent<Raccoon>();
                r.turns = false;
                r.speaker = n == "Nickel" ? "nickel" : "";
                r.enabled = !n.StartsWith("Mug");
            }
            var a = Stage("MugStage", new Vector3(0, 200, 0), "MugWall");
            Who(a, "Mug_Player", "Props/PlayerSign", new Vector3(-.62f, 0, .1f), 0);
            Who(a, "Mug_Nickel", "Props/NickelSign", new Vector3(.62f, 0, .1f), 0);
            Child("Props/EndSet", "PlacardA", a.Find("Mug_Player"), new Vector3(0, .52f, .50f), 0);
            Child("Props/EndSet", "PlacardB", a.Find("Mug_Nickel"), new Vector3(0, .52f, .50f), 0);
            Lamp(a, a.position + new Vector3(-1.6f, 3.2f, 3.6f), new Color(1, .95f, .88f), 34, 12, LightType.Spot,
                 Quaternion.LookRotation(new Vector3(1.6f, -2.2f, -3.6f)), 70, true);
            Lamp(a, a.position + new Vector3(2.4f, 2, 3), new Color(.8f, .88f, 1), 4, 9);
            var b = Stage("CellStage", new Vector3(0, 240, 0), "Cell", "CellWindow", "Bars");
            Who(b, "Nickel", "Props/Nickel", new Vector3(.5f, 0, -.1f), -8);
            Who(b, "Player", "Props/PlayerStand", new Vector3(-.5f, 0, -.1f), 8);
            Lamp(b, b.position + new Vector3(0, 2.3f, -1.9f), new Color(.5f, .7f, 1), 7, 7);
            Lamp(b, b.position + new Vector3(.4f, 2.9f, 3.4f), new Color(1, .78f, .5f), 42, 10, LightType.Spot,
                 Quaternion.LookRotation(new Vector3(-.3f, -1.5f, -3)), 74, true);
            e.mugStage = a;
            e.cellStage = b;
        }
        static void BuildExtra(GameObject sys, Transform lobby)
        {
            const string p = "Assets/Settings/Panel.asset";
            var ps = AssetDatabase.LoadAssetAtPath<UnityEngine.UIElements.PanelSettings>(p);
            if (!ps)
            {
                ps = ScriptableObject.CreateInstance<UnityEngine.UIElements.PanelSettings>();
                AssetDatabase.CreateAsset(ps, p);
            }
            ps.themeStyleSheet =
                AssetDatabase.LoadAssetAtPath<UnityEngine.UIElements.ThemeStyleSheet>("Assets/Resources/UI/Theme.tss");
            ps.scaleMode = UnityEngine.UIElements.PanelScaleMode.ScaleWithScreenSize;
            ps.referenceResolution = new Vector2Int(1920, 1080);
            ps.screenMatchMode = UnityEngine.UIElements.PanelScreenMatchMode.Expand;
            ps.textSettings = ButtonPictures();
            ps.targetTexture = null;
            ps.clearColor = false;
            EditorUtility.SetDirty(ps);
            var g = new GameObject("UI");
            g.SetActive(false);
            var d = g.AddComponent<UnityEngine.UIElements.UIDocument>();
            d.panelSettings = ps;
            g.AddComponent<Ui>().doc = d;
            g.AddComponent<TouchPad>();
            g.SetActive(true);
        }
    }
}
