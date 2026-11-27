using UnityEngine;
using UnityEngine.UI;
using TMPro;
using UnityEditor;
using LessonUI;

public static class PrefabFixer {
    public static void FixPrefabs() {
        // WelcomeScreen modifications
        string welcomePath = "Assets/Prefabs/WelcomeScreen.prefab";
        var welcomeRoot = PrefabUtility.LoadPrefabContents(welcomePath);
        if (welcomeRoot.GetComponent<ScreenSwitcher>() == null) {
            welcomeRoot.AddComponent<ScreenSwitcher>();
        }
        // Add SKIP button if not present
        if (welcomeRoot.transform.Find("SKIP") == null) {
            var skipGO = new GameObject("SKIP");
            skipGO.transform.SetParent(welcomeRoot.transform, false);
            skipGO.AddComponent<RectTransform>();
            var btn = skipGO.AddComponent<Button>();
            btn.interactable = true;
            var txtGO = new GameObject("Text");
            txtGO.transform.SetParent(skipGO.transform, false);
            txtGO.AddComponent<RectTransform>();
            var tmp = txtGO.AddComponent<TextMeshProUGUI>();
            tmp.text = "SKIP";
            skipGO.SetActive(true);
        }
        PrefabUtility.SaveAsPrefabAsset(welcomeRoot, welcomePath);
        PrefabUtility.UnloadPrefabContents(welcomeRoot);

        // LessonContentScreen modifications
        string lessonPath = "Assets/Prefabs/LessonContentScreen.prefab";
        var lessonRoot = PrefabUtility.LoadPrefabContents(lessonPath);
        var btn1 = lessonRoot.transform.Find("Button1");
        var btn2 = lessonRoot.transform.Find("Button2");
        if (btn2 != null) {
            btn2.name = "UNDERSTAND";
            var txt = btn2.GetComponentInChildren<TextMeshProUGUI>();
            if (txt != null) txt.text = "UNDERSTAND";
            var buttonComp = btn2.GetComponent<Button>();
            if (buttonComp != null) buttonComp.interactable = true;
            btn2.gameObject.SetActive(true);
        }
        if (btn1 != null) {
            btn1.gameObject.SetActive(false);
        }
        PrefabUtility.SaveAsPrefabAsset(lessonRoot, lessonPath);
        PrefabUtility.UnloadPrefabContents(lessonRoot);

        Debug.Log("PrefabFixer completed modifications.");
    }
}
