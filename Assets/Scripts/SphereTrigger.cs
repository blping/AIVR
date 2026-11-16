using UnityEngine;
public class SphereTrigger : MonoBehaviour
{
    private Transform target;
    void Start()
    {
        var obj = GameObject.Find("TriggerBox");
        if (obj != null) target = obj.transform;
    }
    void OnCollisionEnter(Collision other)
    {
        if (other.gameObject.name == "TargetPlane" && target != null)
        {
            target.position += new Vector3(0, 3f, 0);
        }
    }
}
