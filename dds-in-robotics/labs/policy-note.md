# Least-privilege follow-up (Lab 16)
Follow the official Jazzy access controls tutorial:
https://docs.ros.org/en/jazzy/Tutorials/Advanced/Security/Access-Controls.html

Use a disposable keystore and isolated domain. Generated demo policies may be broad.
Adapt the official sample to the exact enclave subject and domain. Review the
ROS-to-DDS topic name mapping: chatter uses rt/chatter on DDS-backed conventional
ROS middleware. Retain the required parameter and graph-control permissions.
Set default DENY, re-sign the policy with the authorized Permissions CA, launch the
allowed talker/listener, then try remapping chatter to a harmless prohibited name
(e.g. /yard/denied_demo). The expected result is rejection, not a successful
unapproved publish. Verify the exact behavior with your installed middleware.
Back up the original policy and store the CA private key outside any public repo.
Record sanitized observed output; do not assume this test proves all security.
