using UnityEngine;
public class PressurePlateDoorController : MonoBehaviour {
    public Transform door; // assign in inspector or find by name
    private Vector3 closedPos;
    private Vector3 openPos;
    private bool isOpen = false;
    void Start() {
        if (door == null) {
            var d = GameObject.Find("Door");
            if (d != null) door = d.transform;
        }
        closedPos = door.position;
        openPos = new Vector3(closedPos.x, 4.5f, closedPos.z);
    }
    void OnTriggerEnter(Collider other) {
        if (!isOpen && other.gameObject.name == "TestSphere") {
            isOpen = true;
            StopAllCoroutines();
            StartCoroutine(MoveDoor(openPos));
            Debug.Log("Door opening");
        }
    }
    void OnTriggerExit(Collider other) {
        if (isOpen && other.gameObject.name == "TestSphere") {
            isOpen = false;
            StopAllCoroutines();
            StartCoroutine(MoveDoor(closedPos));
            Debug.Log("Pressure plate released: closing door");
        }
    }
    System.Collections.IEnumerator MoveDoor(Vector3 target) {
        while (Vector3.Distance(door.position, target) > 0.01f) {
            door.position = Vector3.MoveTowards(door.position, target, 2f * Time.deltaTime);
            yield return null;
        }
        door.position = target;
    }
}
